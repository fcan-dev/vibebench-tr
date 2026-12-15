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
        for entry in m["models"]:
            fp = ROOT / entry["file"]
            self.assertTrue(fp.is_file(), entry["file"])
            doc = json.loads(fp.read_text(encoding="utf-8"))
            self.assertEqual(doc["id"], entry["id"])
            self.assertIsInstance(doc["results"], list)
            self.assertGreater(len(doc["results"]), 0)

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


if __name__ == "__main__":
    unittest.main()
