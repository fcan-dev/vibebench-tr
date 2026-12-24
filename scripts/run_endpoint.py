#!/usr/bin/env python3
"""Ask unanswered questions from data/questions.json to the endpoint in a model file.

Usage:
  python3 scripts/run_endpoint.py --model-file data/models/bilge-9b-base.json
  python3 scripts/run_endpoint.py --model-file ... --base-url http://127.0.0.1:8095/v1

- Reads the endpoint card in the model JSON (endpoint.base_url / endpoint.model / endpoint.api).
- Only asks questions that have no result yet (so a PR adding a question can be answered
  incrementally). Existing results are kept; new ones are appended in question order.
- Writes the updated model JSON back (pretty, UTF-8). Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# `run` keys this runner understands: either they are sent in the request, or they describe the run
# itself (date/note/do_sample, which vLLM infers from temperature=0). Anything else in a `run` block
# would be a setting recorded but never sent — that is a data bug, so the runner refuses instead of
# silently answering with different sampling than the model file claims.
RUN_KEYS_SENT = {"max_tokens", "temperature", "top_p", "top_k", "min_p", "repetition_penalty",
                 "presence_penalty", "thinking", "thinking_token_budget", "system_prompt"}
RUN_KEYS_METADATA = {"date", "note", "do_sample"}
HANDLED_RUN_KEYS = RUN_KEYS_SENT | RUN_KEYS_METADATA


def completions_payload(model: str, prompt: str, max_tokens: int, temperature: float,
                        top_p: float | None = 1.0, repetition_penalty: float | None = 1.0,
                        top_k: int | None = None, presence_penalty: float | None = None,
                        min_p: float | None = None) -> dict:
    """Request body for /v1/completions. A None sampling value is left out entirely
    (some model cards forbid a parameter — e.g. MagibuMelez: no repetition penalty)."""
    payload = {"model": model, "prompt": prompt, "max_tokens": max_tokens, "temperature": temperature}
    if top_p is not None and top_p > 0:
        payload["top_p"] = top_p
    if repetition_penalty is not None:
        payload["repetition_penalty"] = repetition_penalty
    if top_k is not None:
        payload["top_k"] = top_k
    if presence_penalty is not None:
        payload["presence_penalty"] = presence_penalty
    if min_p is not None:
        payload["min_p"] = min_p
    return payload


def chat_payload(model: str, messages: list[dict], max_tokens: int, temperature: float,
                 top_p: float | None = 1.0, repetition_penalty: float | None = 1.0,
                 top_k: int | None = None, thinking: bool | None = None,
                 thinking_token_budget: int | None = None,
                 presence_penalty: float | None = None,
                 min_p: float | None = None) -> dict:
    """Request body for /v1/chat/completions (same None-means-omit rule).

    `thinking` is sent as chat_template_kwargs={"enable_thinking": ...} — models with a thinking
    channel (MagibuMelez) want it stated explicitly on every request. `thinking_token_budget`
    caps the thinking channel; max_tokens then covers thinking + answer."""
    payload = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature}
    if top_p is not None and top_p > 0:
        payload["top_p"] = top_p
    if repetition_penalty is not None:
        payload["repetition_penalty"] = repetition_penalty
    if top_k is not None:
        payload["top_k"] = top_k
    if presence_penalty is not None:
        payload["presence_penalty"] = presence_penalty
    if min_p is not None:
        payload["min_p"] = min_p
    if thinking is not None:
        payload["chat_template_kwargs"] = {"enable_thinking": bool(thinking)}
    if thinking_token_budget is not None:
        payload["thinking_token_budget"] = thinking_token_budget
    return payload


def ask_completions(base_url: str, model: str, prompt: str, max_tokens: int, temperature: float,
                    top_p: float | None = 1.0, repetition_penalty: float | None = 1.0,
                    top_k: int | None = None, presence_penalty: float | None = None,
                    min_p: float | None = None):
    payload = completions_payload(model, prompt, max_tokens, temperature, top_p,
                                  repetition_penalty, top_k, presence_penalty, min_p)
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        base_url.rstrip("/") + "/completions", data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer EMPTY"},
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=300) as r:
        j = json.load(r)
    dt = time.perf_counter() - t0
    ch = j["choices"][0]
    usage = j.get("usage") or {}
    ct = usage.get("completion_tokens") or 0
    return {
        "answer": ch.get("text", ""),
        "finish_reason": ch.get("finish_reason"),
        "latency_ms": int(dt * 1000),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": ct,
        "tok_s": round(ct / dt, 2) if dt > 0 and ct else None,
    }


def ask_chat(base_url: str, model: str, prompt: str, max_tokens: int, temperature: float,
             system_prompt: str | None = None, top_p: float | None = 1.0,
             repetition_penalty: float | None = 1.0, top_k: int | None = None,
             thinking: bool | None = None, thinking_token_budget: int | None = None,
             presence_penalty: float | None = None,
             min_p: float | None = None):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    payload = chat_payload(model, messages, max_tokens, temperature, top_p,
                           repetition_penalty, top_k, thinking, thinking_token_budget,
                           presence_penalty, min_p)
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions", data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer EMPTY"},
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=300) as r:
        j = json.load(r)
    dt = time.perf_counter() - t0
    ch = j["choices"][0]
    usage = j.get("usage") or {}
    ct = usage.get("completion_tokens") or 0
    content = ch["message"].get("content", "") or ""
    # a served model with a thinking channel returns it separately (reasoning / reasoning_content);
    # some templates instead leave the thinking inline as plain text <think>…</think> in content
    # (Ersa, Cisimcik) — split that out so the thinking block stays separate from the answer.
    reasoning = ch["message"].get("reasoning") or ch["message"].get("reasoning_content")
    if not reasoning and "</think>" in content:
        pre, _, post = content.partition("</think>")
        if pre.lstrip().startswith("<think>"):
            pre = pre.lstrip()[len("<think>"):]
        reasoning = pre.strip()
        content = post.strip()
    out = {
        "answer": content,
        "finish_reason": ch.get("finish_reason"),
        "latency_ms": int(dt * 1000),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": ct,
        "tok_s": round(ct / dt, 2) if dt > 0 and ct else None,
    }
    if reasoning:
        out["thinking"] = reasoning
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model-file", required=True, help="path to data/models/<id>.json")
    ap.add_argument("--questions", default=str(ROOT / "data/questions.json"))
    ap.add_argument("--base-url", default=None, help="override endpoint.base_url")
    ap.add_argument("--max-tokens", type=int, default=None, help="override run.max_tokens")
    ap.add_argument("--temperature", type=float, default=None, help="override run.temperature")
    ap.add_argument("--force", action="store_true", help="re-ask all questions (replace existing results)")
    ap.add_argument("--top-p", type=float, default=None, help="override run.top_p")
    ap.add_argument("--repetition-penalty", type=float, default=None,
                    help="override run.repetition_penalty (use --no-repetition-penalty to omit the field)")
    ap.add_argument("--no-repetition-penalty", action="store_true",
                    help="do not send repetition_penalty at all (model cards that forbid it)")
    ap.add_argument("--top-k", type=int, default=None, help="override run.top_k (omitted when unset)")
    ap.add_argument("--presence-penalty", type=float, default=None,
                    help="override run.presence_penalty (omitted when unset)")
    ap.add_argument("--min-p", type=float, default=None,
                    help="override run.min_p (omitted when unset)")
    ap.add_argument("--thinking", action="store_true", help="force chat_template_kwargs enable_thinking=true")
    ap.add_argument("--no-thinking", action="store_true", help="force enable_thinking=false")
    args = ap.parse_args(argv)

    mpath = Path(args.model_file)
    model = json.loads(mpath.read_text(encoding="utf-8"))
    questions = json.loads(Path(args.questions).read_text(encoding="utf-8"))["questions"]
    ep = model.get("endpoint", {})
    run = model.get("run", {})
    unsent = sorted(set(run) - HANDLED_RUN_KEYS)
    if unsent:
        print(f"error: {mpath.name}: 'run' records {', '.join(unsent)}, which this runner never "
              f"sends — drop the key or implement it in scripts/run_endpoint.py, so the card matches "
              f"the request", file=sys.stderr)
        return 2
    base_url = args.base_url or ep.get("base_url")
    model_id = ep.get("model") or model.get("id")
    api = ep.get("api", "openai-completions")
    max_tokens = args.max_tokens if args.max_tokens is not None else int(run.get("max_tokens", 256))
    temperature = args.temperature if args.temperature is not None else float(run.get("temperature", 0.0))
    top_p = args.top_p if args.top_p is not None else float(run.get("top_p", 1.0))
    if args.no_repetition_penalty:
        repetition_penalty = None
    elif args.repetition_penalty is not None:
        repetition_penalty = args.repetition_penalty
    else:
        rp = run.get("repetition_penalty", 1.0)
        repetition_penalty = None if rp is None else float(rp)
    top_k = args.top_k if args.top_k is not None else run.get("top_k")
    if args.presence_penalty is not None:
        presence_penalty = args.presence_penalty
    else:
        pp = run.get("presence_penalty")
        presence_penalty = None if pp is None else float(pp)
    if args.min_p is not None:
        min_p: float | None = float(args.min_p)
    else:
        mp = run.get("min_p")
        min_p = None if mp is None else float(mp)
    if args.thinking:
        thinking: bool | None = True
    elif args.no_thinking:
        thinking = False
    else:
        thinking = run.get("thinking")
    thinking_token_budget = run.get("thinking_token_budget")
    system_prompt = run.get("system_prompt") or model.get("system_prompt")
    if not base_url:
        print("error: no endpoint.base_url in model file (or pass --base-url)", file=sys.stderr)
        return 2

    done = {r["question_id"] for r in model.get("results", [])}
    missing = questions if args.force else [q for q in questions if q["id"] not in done]
    if not missing:
        print("all questions already answered")
        return 0
    print(f"asking {len(missing)} unanswered question(s) -> {base_url} ({api}, model={model_id})")
    ask = ask_chat if api == "openai-chat" else ask_completions
    if args.force:
        model["results"] = []
    for q in missing:
        print(f"  {q['id']} ...", end=" ", flush=True)
        if ask is ask_chat:
            r = ask_chat(base_url, model_id, q["text"], max_tokens, temperature, system_prompt,
                         top_p=top_p, repetition_penalty=repetition_penalty, top_k=top_k,
                         thinking=thinking, thinking_token_budget=thinking_token_budget,
                         presence_penalty=presence_penalty, min_p=min_p)
        else:
            prompt = q["text"]
            if system_prompt:
                prompt = f"Sistem: {system_prompt}\n\nKullanıcı: {q['text']}\nAsistan:"
            r = ask_completions(base_url, model_id, prompt, max_tokens, temperature,
                                top_p=top_p, repetition_penalty=repetition_penalty, top_k=top_k,
                                presence_penalty=presence_penalty, min_p=min_p)
        r["question_id"] = q["id"]
        model.setdefault("results", []).append(r)
        print(f"{r['completion_tokens']} tok, {r['latency_ms'] / 1000:.1f}s, {r['tok_s']} tok/s")
        # keep results in question order
        order = {qq["id"]: i for i, qq in enumerate(questions)}
        model["results"].sort(key=lambda x: order.get(x["question_id"], 10**9))
        mpath.write_text(json.dumps(model, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"updated {mpath}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
