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
| `magibu-melez` | [`alibayram/magibu-melez`](https://huggingface.co/alibayram/magibu-melez) | self-hosted vLLM 0.35.0 + `magibu-vllm` plugin, BF16, `max_model_len=16384`, 2× A40 48 GB — 7.36 tok/s | 34.3B Mamba-3 + global-attention hybrid with vision, gated repo, served by the author's vLLM plugin (`--reasoning-parser magibu`, repetition guard on) (`/v1/chat/completions`); licence `apache-2.0` |
| `ersa-bilge-9b-chat-tr` | [`ersaayan/Ersa-Bilge-9B-Chat-TR`](https://huggingface.co/ersaayan/Ersa-Bilge-9B-Chat-TR) | self-hosted vLLM 0.35.0, BF16, `max_model_len=8192`, fp8 KV, RTX 3090 Ti — ~45 tok/s | Bilge-9B-base SFT, Turkish chat template, hybrid thinking (off here, `enable_thinking=false`); licence `bilge-community-1.0`. The viewer has a toggle to show the community [PR #1](https://github.com/fcan-dev/vibebench-tr/pull/1) benchmark by ersaayan (Colab L4, 512 max tokens) |
| `cisimcik-4b` | [`cisimcik/cisimcik-4b`](https://huggingface.co/cisimcik/cisimcik-4b) | self-hosted vLLM 0.35.0, BF16, Qwen3.5 hybrid (Gated DeltaNet + full attention), `max_model_len=8192`, fp8 KV, RTX 3090 Ti — ~66 tok/s | 4.2B Turkish-first instruct, hybrid thinking (off here, `enable_thinking=false`); licence `apache-2.0` |
| `magibu-melez-4bit` | [`alibayram/magibu-melez-vllm-4bit`](https://huggingface.co/alibayram/magibu-melez-vllm-4bit) | self-hosted vLLM 0.35.0 + `magibu-vllm` 0.2.0, W4A16, `max_model_len=4096`, `max-num-seqs 1`, int8 state, vision tower skipped, 22.5/24.6 GB on RTX 3090 Ti — ~13.7 tok/s | 4-bit single-card serving of the same MagibuMelez (text-only here; thinking off) |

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

**MagibuMelez** (the model's own `generation_config.json`, `/v1/chat/completions`)

```
max_tokens = 512, temperature = 0.3, top_p = 0.95, top_k = 64, do_sample = True
(no repetition_penalty at all — the model card forbids one, it breaks its merged Turkish tokens;
 thinking channel off; system turn left to the repo template's own default Turkish message)
```

MagibuMelez is not in `transformers`/vLLM yet, so it runs through the author's `magibu-vllm` plugin
(`pip install --no-deps vllm_eklentisi`, pinned to vLLM 0.35.0). The answers, not the speed, are the
point of the comparison.

**Ersa-Bilge-9B-Chat-TR** (model-card recommended sampling, `/v1/chat/completions`)

```
max_tokens = 1024, temperature = 0.6, top_p = 0.95, top_k = 20,
presence_penalty = 0.5, repetition_penalty = 1.0 (thinking off, enable_thinking=false)
```

The card forbids `repetition_penalty > 1.0` (in vLLM it also penalises the prompt's `<|im_end|>`
stop token, so the model never stops) and recommends `presence_penalty = 0.5`. Thinking channel is off.
The model file also carries the community [PR #1](https://github.com/fcan-dev/vibebench-tr/pull/1) run (by ersaayan, Colab L4, `max_tokens=512`,
T 0.6 / P 0.95 / K 20 / PP 0.5 applied via `--override-generation-config`) under `community`; the
viewer shows our run by default and switches card + answers to it with a toggle.

**Cisimcik-4B** (model-card recommended sampling, `/v1/chat/completions`)

```
max_tokens = 4096, temperature = 0.7, top_p = 0.8, top_k = 20 (thinking off, enable_thinking=false)
```

Its chat template defaults to thinking on, so the row sends `enable_thinking=false` explicitly.
No repetition/presence penalty is sent (the card names none).

**MagibuMelez 4-bit** (single 3090 Ti, model's own `generation_config.json`, `/v1/chat/completions`)

```
max_tokens = 512, temperature = 0.3, top_p = 0.95, top_k = 64 (thinking off)
```

The 4-bit W4A16 build fits a 24 GB card for single-user text when context is cut to 4096,
`max-num-seqs` to 1, the vision tower is left unloaded and the Mamba-3 conversation state is int8:
20.21 GiB of weights + 2.56 GiB KV/state pool at `--gpu-memory-utilization 0.97` (~22.5/24.6 GB used).
No repetition penalty (card forbids it).

## Licence

Model outputs and model names belong to their respective models/authors under their own licences
(e.g. Bilge-9B-base: `bilge-community-1.0`). The benchmark data and viewer code are provided for
benchmark presentation; see each model file for its licence field.
