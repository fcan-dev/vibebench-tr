---
title: VibeBench TR
emoji: 🧪
colorFrom: red
colorTo: gray
sdk: static
pinned: false
---

# VibeBench TR — Turkish LLM benchmark

**VibeBench TR** is an open, qualitative benchmark for **all Turkish LLMs**. A hand-written
Turkish question bank is sent to each configured model, one fresh session per question, and the
answers are shown for human judgement (there is no automatic score).

- **Repo:** https://github.com/fcan-dev/vibebench-tr (PRs welcome — add questions, models, answers, tests)
- **Questions:** `data/questions.json` (`Q1`…`Q8`, may grow)
- **Models:** one JSON per model under `data/models/<id>.json`, listed in `data/manifest.json`

## Models currently in the benchmark

| id | model | endpoint / serving | notes |
|---|---|---|---|
| `bilge-9b-base` | [`BILGEM-AI/Bilge-9B-base`](https://huggingface.co/BILGEM-AI/Bilge-9B-base) | self-hosted vLLM, BF16, `max_model_len=40960`, fp8 KV, RTX 3090 Ti — ~49.8 tok/s | base model, no chat template (`/v1/completions`); licence `bilge-community-1.0` |

Each model file holds its **endpoint card** (base URL, API, model id, serving/VRAM facts) and its
**answers** with tokens / latency / tok/s. The viewer renders all models from `data/manifest.json`
and marks any unanswered question as “not answered yet” — so a model doesn't need to be complete
to be in the benchmark.

## Repo layout

```
index.html                  static viewer (Space front page; no build step)
data/manifest.json          list of model result files
data/questions.json         question bank (PRs add questions here)
data/models/<id>.json       endpoint card + serving facts + run settings + answers
scripts/validate.py         data schema validation (run by CI)
scripts/run_endpoint.py     stdlib runner: asks unanswered questions to an endpoint
tests/test_data.py          unittest suite for data / validator
CONTRIBUTING.md             how to add questions, models/endpoints, answers, tests
.github/workflows/validate.yml  CI: validate + tests on push / PR
```

## Adding to the benchmark

- **A question:** append `{ "id": "Q9", "text": "…" }` to `data/questions.json` (IDs unique,
  `Q<number>`, don't renumber). Open a PR — leaving it unanswered is fine.
- **A model / endpoint:** copy `data/models/bilge-9b-base.json`, change `id`, `name`, `hf_model`,
  `endpoint`, `serving`, clear `results`, add an entry in `data/manifest.json`, then run
  `python3 scripts/run_endpoint.py --model-file data/models/<id>.json` to fill answers.
- **Tests:** add unittest cases under `tests/` (CI discovers them).

See [CONTRIBUTING.md](CONTRIBUTING.md) for details and the local preview command
(`python3 -m http.server 8000`).

## Decoding used for the current Bilge-9B run

```
max_tokens = 2048, temperature = 0.6, top_p = 0.9, repetition_penalty = 1.1
(do_sample=True, one fresh /v1/completions request per question)
```

Bilge-9B-base has no chat template, so the system prompt is applied as a plain prompt prefix
(`Sistem: ... / Kullanıcı: ... / Asistan:`). The system prompt (stored in
`data/models/<id>.json` under `run.system_prompt`) asks the model to answer directly, avoid
exam-style additions (points, choices, "Tamamla"), and end with the exact answer on a
`Cevap: ...` line.

## Licence

Model outputs and model names belong to their respective models/authors under their own licences
(e.g. Bilge-9B-base: `bilge-community-1.0`). The benchmark data and viewer code are provided for
benchmark presentation; see each model file for its licence field.
