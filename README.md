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
| `bilge-9b-base` | [`BILGEM-AI/Bilge-9B-base`](https://huggingface.co/BILGEM-AI/Bilge-9B-base) | self-hosted vLLM 0.35.0, BF16, `max_model_len=40960`, fp8 KV, RTX 3090 Ti — ~49.8 tok/s | base model, no chat template (`/v1/completions`); licence `bilge-community-1.0` |
| `kivilcim-bilge-9b-instruct-tr` | [`merterbak/Kivilcim-Bilge-9B-Instruct-TR`](https://huggingface.co/merterbak/Kivilcim-Bilge-9B-Instruct-TR) | self-hosted vLLM 0.35.0, BF16, `max_model_len=40960`, fp8 KV, RTX 3090 Ti — ~44.5 tok/s | instruct + DPO, Turkish chat template (`/v1/chat/completions`); licence `bilge-community-1.0` |
| `kumru-2b` | [`vngrs/Kumru-2B`](https://huggingface.co/vngrs/Kumru-2B) | self-hosted vLLM 0.35.0, BF16, `max_model_len=8192`, fp8 KV, RTX 3090 Ti — ~142.3 tok/s | 2B Turkish-first instruct model, built-in Turkish chat template (`/v1/chat/completions`); licence `apache-2.0` |
| `tigin-9b-instruct` | [`OrkhonAI/Tigin-9B-Instruct`](https://huggingface.co/OrkhonAI/Tigin-9B-Instruct) | self-hosted vLLM 0.35.0, BF16, `max_model_len=40960`, fp8 KV, RTX 3090 Ti — ~43.9 tok/s | Bilge-9B-base fine-tune, plain ChatML template (`chat_template.jinja`), greedy decoding (`/v1/chat/completions`); licence `bilge-community-1.0` |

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

## Decoding used for the current runs

**Bilge-9B-base** (model-card generation settings)

```
max_tokens = 64, temperature = 0.6, top_p = 0.9, repetition_penalty = 1.1
(do_sample=True, one fresh /v1/completions request per question)
```

Bilge-9B-base has no chat template, so the simple system prompt stored in
`data/models/bilge-9b-base.json` under `run.system_prompt` is applied as a plain prompt prefix
(`Sistem: ... / Kullanıcı: ... / Asistan:`), one fresh `/v1/completions` request per question.

**Kıvılcım-Bilge-9B-Instruct-TR** (model-card recommended settings, `/v1/chat/completions`)

```
max_tokens = 512, temperature = 0.6, top_p = 0.9, repetition_penalty = 1.0
(do_sample=True, Turkish chat template, model default system prompt, one fresh request per question)
```

**Kumru-2B** (model-card recommended settings, `/v1/chat/completions`)

```
max_tokens = 512, temperature = 0.7, top_p = 0.9, repetition_penalty = 1.1
(do_sample=True, built-in Turkish chat template, model-card system prompt, one fresh request per question)
```

**Tigin-9B-Instruct** (model-card recommended settings, `/v1/chat/completions`)

```
max_tokens = 512, greedy decoding (temperature = 0, do_sample=False), top_p = 1.0, repetition_penalty = 1.0
(plain ChatML template `chat_template.jinja`, no default system turn, one fresh request per question)
```

## Licence

Model outputs and model names belong to their respective models/authors under their own licences
(e.g. Bilge-9B-base: `bilge-community-1.0`). The benchmark data and viewer code are provided for
benchmark presentation; see each model file for its licence field.
