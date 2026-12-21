# Contributing

Thanks for helping grow the Turkish LLM question bank! Everything is plain JSON + one static page.

## Add a question

1. Edit `data/questions.json` and append an entry:

   ```json
   { "id": "Q9", "text": "Yeni sorunuz buraya." }
   ```

   Rules (enforced by `scripts/validate.py`):
   - `id` must be unique, non-empty, and match `Q<number>` (e.g. `Q9`). Don't renumber existing IDs.
   - `text` must be a non-empty string. Keep one question per entry.
   - Prefer concise, self-contained Turkish prompts (the question bank tests Turkish
     understanding / reasoning / wordplay).
2. (Optional) Let a model answer the new question — after the endpoint is running:

   ```sh
   python3 scripts/run_endpoint.py --model-file data/models/bilge-9b-base.json
   ```

   This asks **only unanswered questions** to the endpoint recorded in that model file and appends
   the results. If you cannot reach the endpoint, open the PR with just the question — the UI shows
   "not answered yet" for missing answers.
3. Run validation locally:

   ```sh
   python3 scripts/validate.py
   python3 -m unittest discover -s tests -t .
   ```
4. Open a PR. The GitHub Action runs the same checks.

## Add a model / another endpoint

Copy `data/models/bilge-9b-base.json`, change `id`, `name`, `hf_model`, `endpoint`, `serving`
and `release`, clear `results`, then add an entry to `data/manifest.json`.
`release` is the model's release month as `"YYYY-MM"` (e.g. `"2026-12"`); use `null` if the
release month is unknown and fill it in later.

```json
{ "id": "my-model", "file": "data/models/my-model.json" }
```

Then run `scripts/run_endpoint.py --model-file data/models/my-model.json`.
The viewer renders one answer block per model in manifest order.

For a model that uses the OpenAI **chat** API instead of `/v1/completions`, set
`"endpoint": { "api": "openai-chat", ... }` (runner sends `messages` instead of `prompt`).

Sampling comes from the model file's `run` block (CLI flags `--max-tokens/--temperature/--top-p/
--top-k/--presence-penalty/--repetition-penalty/--no-repetition-penalty/--thinking/--no-thinking` override it). Use the
model card's own settings and prefer `generation_config.json` over our habits: a `null` value means
*do not send that field at all* — e.g. MagibuMelez forbids a repetition penalty, and its `top_k = 64`
is only applied because `run.top_k` is set. `run.thinking: true` sends
`chat_template_kwargs={"enable_thinking": true}`, and `run.thinking_token_budget` caps the thinking
channel; when thinking is on, `max_tokens` covers thinking **and** answer, and the returned
`reasoning` is stored per answer as `thinking`.

Store answers as returned by the model.

## Add tests

`tests/test_data.py` uses only the stdlib `unittest` module; the validator helper functions are
importable from `scripts/validate.py` (e.g. `validate_questions(obj)`). Add cases there or a new
`tests/test_*.py` file. CI discovers everything under `tests/`.

## Local preview

```sh
python3 scripts/bundle_data.py  # regenerate the viewer after changing data/*.json or data/models/*.json
python3 -m http.server 8000     # then open http://localhost:8000
```

The JSON files are the source of truth. Commit the regenerated `index.html` with any data changes; CI checks that the embedded data is current.
