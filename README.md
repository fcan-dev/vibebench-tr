---
title: Bilge-9B Vibe Bench
emoji: 🇹🇷
colorFrom: red
colorTo: gray
sdk: static
pinned: false
---

# Bilge-9B Vibe Bench

Qualitative Turkish LLM benchmark for [BILGEM-AI/Bilge-9B-base](https://huggingface.co/BILGEM-AI/Bilge-9B-base).
A hand-written Turkish question bank is sent to one model, one fresh session per question; the
answers are shown for human judgement (there is no automatic score).

- **Live view:** this Space's `index.html` reads `data/manifest.json`, `data/questions.json` and
  `data/models/*.json` (no build step, static files only).
- **Questions:** `data/questions.json` — 8 questions (`Q1`…`Q8`).
- **Model + endpoint card + answers:** `data/models/bilge-9b-base.json`.

## Model / endpoint card (summary)

| | |
|---|---|
| Model | `BILGEM-AI/Bilge-9B-base` (BF16, dense Qwen3, 36 layers, 40,960 ctx, vocab 144,000) |
| Licence | `bilge-community-1.0` |
| Endpoint | `http://192.168.1.8:8095/v1` · API `openai-completions` · model id `bilge-9b-base` (LAN only) |
| Serving | vLLM 0.34.1-dev, BF16, fp8 KV cache, `max_model_len=40960`, RTX 3090 Ti 24 GB |
| VRAM | 16.83 GiB weights + 5.09 GiB KV cache + overhead |
| Decode | ~49.8 tok/s |
| Notes | Base model, **no chat template** → `/v1/completions` only (not chat completions) |

The same card lives in `data/models/bilge-9b-base.json` (including every answer's tokens, latency
and tok/s), and is rendered at the top of the Space.

## Run decoding used

```
max_tokens = 256, temperature = 0.0, top_p = 1.0, one fresh /v1/completions request per question
```

## Repo layout

```
index.html                  static viewer (HF Space front page)
data/manifest.json          list of model result files
data/questions.json         question bank (PRs add questions here)
data/models/<id>.json       endpoint card + serving facts + run settings + answers
scripts/validate.py         data schema validation (also run by CI)
scripts/run_endpoint.py     stdlib runner: fills missing answers for a model file
tests/test_data.py          unittest suite for the data / validator
CONTRIBUTING.md             how to add questions, answers, tests
.github/workflows/validate.yml  CI: validate + tests on push / PR
```

## Local preview

```sh
python3 -m http.server 8000   # then open http://localhost:8000
```

(The viewer fetches `data/*.json`, so serve it over HTTP instead of opening `index.html` via `file://`.)

## Contributing

Anyone can add a question by editing `data/questions.json` and opening a PR — see
[CONTRIBUTING.md](CONTRIBUTING.md). CI runs `scripts/validate.py` and the unittest suite.

## Licence

Bilge-9B-base and its outputs are governed by the
[BİLGEM Bilge Community License](https://huggingface.co/BILGEM-AI/Bilge-9B-base) (`bilge-community-1.0`).
This viewer/repo code is provided as-is for benchmark presentation.
