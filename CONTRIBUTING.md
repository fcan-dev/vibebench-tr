# Contributing

Everything is plain JSON plus one static page. The files under `data/` are the source of
truth; `index.html` embeds them and must be regenerated whenever data changes.

## Add a question

Append an entry to `data/questions.json`:

```json
{ "id": "Q9", "text": "Yeni sorunuz buraya." }
```

- IDs are unique and match `Q<number>`.
- An ID belongs to its question **text**, not to its position: if you reorder the bank, move
  the IDs with the texts and renumber every `results[].question_id` (including
  `community.results`) in the same commit.
- Keep prompts concise, self-contained Turkish.

You do not need to provide answers — open a PR with just the question and the UI will show
"not answered yet".

## Add a model

1. Copy `data/models/bilge-9b-base.json`; edit `id`, `name`, `hf_model`, `release`
   (`"YYYY-MM"`, or `null` if unknown), `endpoint` and `serving`; clear `results`.
2. Add it to `data/manifest.json`:
   ```json
   { "id": "my-model", "file": "data/models/my-model.json" }
   ```
3. Serve the model and fill in the answers:

   ```sh
   python3 scripts/run_endpoint.py --model-file data/models/my-model.json
   ```

   The runner asks only unanswered questions — serve the model with any OpenAI-compatible
   endpoint (the existing rows use vLLM 0.35.0, BF16, `--kv-cache-dtype fp8`) and point the
   model file's `endpoint` at it.

A few rules the data files follow:

- Set `endpoint.api` to `openai-chat` or `openai-completions` to match the model.
- Use the model card's own sampling settings in the `run` block; a `null` value means
  "do not send that field". The runner rejects any `run` key it cannot send, and CLI flags
  can override the file.
- Output caps: run at the card's cap; if an answer fills it (`finish_reason: length`),
  repeat the whole run once at double the cap — never twice.
- Store answers exactly as the model returned them.

## Tests and local preview

```sh
python3 scripts/validate.py                       # data schema
python3 -m unittest discover -s tests -t .        # unittest, stdlib only
python3 scripts/bundle_data.py                    # regenerate the viewer
python3 -m http.server 8000                       # preview at http://localhost:8000
```

Commit the regenerated `index.html` together with any data change; CI runs the same
checks (and verifies the embedded data is current).
