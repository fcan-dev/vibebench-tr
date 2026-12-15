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


def ask_completions(base_url: str, model: str, prompt: str, max_tokens: int, temperature: float,
                    top_p: float = 1.0, repetition_penalty: float = 1.0):
    payload = {
        "model": model, "prompt": prompt, "max_tokens": max_tokens,
        "temperature": temperature, "repetition_penalty": repetition_penalty,
    }
    if top_p and top_p > 0:
        payload["top_p"] = top_p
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
             system_prompt: str | None = None, top_p: float = 1.0, repetition_penalty: float = 1.0):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    payload = {
        "model": model, "messages": messages,
        "max_tokens": max_tokens, "temperature": temperature,
        "repetition_penalty": repetition_penalty,
    }
    if top_p and top_p > 0:
        payload["top_p"] = top_p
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
    return {
        "answer": ch["message"].get("content", ""),
        "finish_reason": ch.get("finish_reason"),
        "latency_ms": int(dt * 1000),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": ct,
        "tok_s": round(ct / dt, 2) if dt > 0 and ct else None,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model-file", required=True, help="path to data/models/<id>.json")
    ap.add_argument("--questions", default=str(ROOT / "data/questions.json"))
    ap.add_argument("--base-url", default=None, help="override endpoint.base_url")
    ap.add_argument("--max-tokens", type=int, default=None, help="override run.max_tokens")
    ap.add_argument("--temperature", type=float, default=None, help="override run.temperature")
    ap.add_argument("--force", action="store_true", help="re-ask all questions (replace existing results)")
    ap.add_argument("--top-p", type=float, default=None, help="override run.top_p")
    ap.add_argument("--repetition-penalty", type=float, default=None, help="override run.repetition_penalty")
    args = ap.parse_args(argv)

    mpath = Path(args.model_file)
    model = json.loads(mpath.read_text(encoding="utf-8"))
    questions = json.loads(Path(args.questions).read_text(encoding="utf-8"))["questions"]
    ep = model.get("endpoint", {})
    run = model.get("run", {})
    base_url = args.base_url or ep.get("base_url")
    model_id = ep.get("model") or model.get("id")
    api = ep.get("api", "openai-completions")
    max_tokens = args.max_tokens if args.max_tokens is not None else int(run.get("max_tokens", 256))
    temperature = args.temperature if args.temperature is not None else float(run.get("temperature", 0.0))
    top_p = args.top_p if args.top_p is not None else float(run.get("top_p", 1.0))
    repetition_penalty = (args.repetition_penalty if args.repetition_penalty is not None
                          else float(run.get("repetition_penalty", 1.0)))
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
                         top_p=top_p, repetition_penalty=repetition_penalty)
        else:
            prompt = q["text"]
            if system_prompt:
                prompt = f"Sistem: {system_prompt}\n\nKullanıcı: {q['text']}\nAsistan:"
            r = ask_completions(base_url, model_id, prompt, max_tokens, temperature,
                                top_p=top_p, repetition_penalty=repetition_penalty)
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
