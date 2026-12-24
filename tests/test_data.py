import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate  # noqa: E402


class TestRepoData(unittest.TestCase):
    def test_repo_validates(self):
        self.assertEqual(validate.validate_repo(ROOT), [])

    def test_question_bank(self):
        q = json.loads((ROOT / "data/questions.json").read_text(encoding="utf-8"))
        self.assertEqual(q["schema"], 1)
        self.assertGreaterEqual(len(q["questions"]), 8)
        self.assertEqual(q["questions"][0]["id"], "Q1")
        self.assertTrue(q["questions"][0]["text"].startswith("Ben bir kalemim"))
        self.assertTrue(q["questions"][1]["text"].startswith("Iğdır'ın"))

    def test_manifest_points_to_existing_models(self):
        m = json.loads((ROOT / "data/manifest.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(m["models"]), 1)
        answered = 0
        for entry in m["models"]:
            fp = ROOT / entry["file"]
            self.assertTrue(fp.is_file(), entry["file"])
            doc = json.loads(fp.read_text(encoding="utf-8"))
            self.assertEqual(doc["id"], entry["id"])
            self.assertIsInstance(doc["results"], list)
            answered += len(doc["results"])
        # A model may be listed with no answers yet (CONTRIBUTING: copy a card, clear
        # results), but the benchmark itself must hold answers.
        self.assertGreater(answered, 0)

    def test_run_blocks_only_record_sendable_settings(self):
        """A `run` block must not record a sampling setting the runner never sends.

        KTS's card recommends min_p; a row that stores such a key without the runner sending
        it claims sampling the answers were not produced with.
        """
        import run_endpoint
        m = json.loads((ROOT / "data/manifest.json").read_text(encoding="utf-8"))
        for entry in m["models"]:
            doc = json.loads((ROOT / entry["file"]).read_text(encoding="utf-8"))
            unsent = set(doc.get("run", {})) - run_endpoint.HANDLED_RUN_KEYS
            self.assertFalse(unsent, f"{entry['file']}: run keys never sent: {sorted(unsent)}")

    def test_new_questions_allowed_unanswered(self):
        """A PR can add a question without answers — that must still validate."""
        q = json.loads((ROOT / "data/questions.json").read_text(encoding="utf-8"))
        q["questions"].append({"id": "Q999", "text": "Yeni bir soru."})
        self.assertEqual(validate.validate_questions(q), [])


class TestValidateQuestions(unittest.TestCase):
    def base(self):
        return {"schema": 1, "questions": [{"id": "Q1", "text": "Merhaba?"}]}

    def test_ok(self):
        self.assertEqual(validate.validate_questions(self.base()), [])

    def test_duplicate_id(self):
        obj = self.base()
        obj["questions"].append({"id": "Q1", "text": "tekrar"})
        self.assertTrue(any("duplicate" in e for e in validate.validate_questions(obj)))

    def test_empty_text(self):
        obj = self.base()
        obj["questions"][0]["text"] = "   "
        self.assertTrue(validate.validate_questions(obj))

    def test_bad_id(self):
        obj = self.base()
        obj["questions"][0]["id"] = "question-1"
        self.assertTrue(validate.validate_questions(obj))

    def test_bad_schema(self):
        obj = self.base()
        obj["schema"] = 2
        self.assertTrue(validate.validate_questions(obj))

    def test_empty_array(self):
        self.assertTrue(validate.validate_questions({"schema": 1, "questions": []}))


class TestValidateModel(unittest.TestCase):
    def model(self):
        return {
            "schema": 1, "id": "m", "name": "M", "hf_model": "x/y",
            "release": "2026-12",
            "endpoint": {"base_url": "http://localhost:1/v1", "model": "m"},
            "serving": {}, "run": {},
            "results": [{"question_id": "Q1", "answer": "ok", "completion_tokens": 1,
                         "latency_ms": 10, "tok_s": 0.1}],
        }

    def test_ok(self):
        self.assertEqual(validate.validate_model(self.model(), {"Q1"}), [])

    def test_release_null_allowed(self):
        m = self.model()
        m["release"] = None
        self.assertEqual(validate.validate_model(m, {"Q1"}), [])

    def test_release_bad_format(self):
        m = self.model()
        m["release"] = "Dec 2026"
        self.assertTrue(any("'release'" in e for e in validate.validate_model(m, {"Q1"})))

    def test_release_missing(self):
        m = self.model()
        del m["release"]
        self.assertTrue(any("missing 'release'" in e for e in validate.validate_model(m, {"Q1"})))

    def test_unknown_question_id(self):
        m = self.model()
        m["results"][0]["question_id"] = "Q99"
        self.assertTrue(any("unknown question_id" in e for e in validate.validate_model(m, {"Q1"})))

    def test_empty_answer(self):
        m = self.model()
        m["results"][0]["answer"] = ""
        self.assertTrue(validate.validate_model(m, {"Q1"}))

    def test_duplicate_result(self):
        m = self.model()
        m["results"].append(dict(m["results"][0]))
        self.assertTrue(any("duplicate result" in e for e in validate.validate_model(m, {"Q1"})))

    def test_negative_metric(self):
        m = self.model()
        m["results"][0]["latency_ms"] = -5
        self.assertTrue(validate.validate_model(m, {"Q1"}))


class TestPayload(unittest.TestCase):
    """Sampling parameters are sent exactly as the model file asks: a None value means
    the key is left out (some model cards forbid a parameter outright)."""

    def setUp(self):
        import run_endpoint
        self.re = run_endpoint

    def test_chat_defaults(self):
        p = self.re.chat_payload("m", [{"role": "user", "content": "x"}], 512, 0.6)
        self.assertEqual(p["repetition_penalty"], 1.0)
        self.assertNotIn("top_k", p)

    def test_omitted_repetition_penalty_and_top_k(self):
        p = self.re.chat_payload("m", [{"role": "user", "content": "x"}], 512, 0.3,
                                 top_p=0.95, repetition_penalty=None, top_k=64)
        self.assertNotIn("repetition_penalty", p)
        self.assertEqual(p["top_k"], 64)
        self.assertEqual(p["top_p"], 0.95)

    def test_completions_payload(self):
        p = self.re.completions_payload("m", "prompt", 64, 0.6, top_p=0.9,
                                        repetition_penalty=1.1, top_k=None)
        self.assertEqual(p["prompt"], "prompt")
        self.assertEqual(p["repetition_penalty"], 1.1)
        self.assertNotIn("top_k", p)

    def test_thinking_kwargs(self):
        p = self.re.chat_payload("m", [{"role": "user", "content": "x"}], 2048, 0.3,
                                 thinking=True, thinking_token_budget=1024)
        self.assertEqual(p["chat_template_kwargs"], {"enable_thinking": True})
        self.assertEqual(p["thinking_token_budget"], 1024)

    def test_thinking_unset_sends_nothing(self):
        p = self.re.chat_payload("m", [{"role": "user", "content": "x"}], 512, 0.3)
        self.assertNotIn("chat_template_kwargs", p)
        self.assertNotIn("thinking_token_budget", p)

    def test_min_p_sent_when_recorded(self):
        p = self.re.chat_payload("m", [{"role": "user", "content": "x"}], 1024, 0.6,
                                 top_p=0.9, top_k=20, min_p=0.05)
        self.assertEqual(p["min_p"], 0.05)
        q = self.re.completions_payload("m", "p", 256, 0.6)
        self.assertNotIn("min_p", q)

    def test_magibu_model_file_omits_penalty(self):
        """MagibuMelez runs with its own card settings: no repetition penalty, top_k 64."""
        doc = json.loads((ROOT / "data/models/magibu-melez.json").read_text(encoding="utf-8"))
        run = doc["run"]
        self.assertIsNone(run["repetition_penalty"])
        self.assertEqual((run["temperature"], run["top_p"], run["top_k"]), (0.3, 0.95, 64))
        p = self.re.chat_payload("magibu-melez", [{"role": "user", "content": "x"}],
                                 run["max_tokens"], run["temperature"], run["top_p"],
                                 run["repetition_penalty"], run["top_k"])
        self.assertNotIn("repetition_penalty", p)
        self.assertEqual(p["top_k"], 64)


if __name__ == "__main__":
    unittest.main()
