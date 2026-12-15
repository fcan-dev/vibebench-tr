#!/usr/bin/env python3
"""Validate the vibe-bench data files (questions, manifest, model result files).

Usage: python3 scripts/validate.py [repo_root]
Exit code 0 when valid, 1 with messages otherwise. Stdlib only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

QID_RE = re.compile(r"^Q\d+$")
RELEASE_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate_questions(obj) -> list[str]:
    """Validate the questions document (dict with schema + questions list)."""
    errs: list[str] = []
    if not isinstance(obj, dict):
        return ["questions.json must be a JSON object with 'schema' and 'questions'"]
    if obj.get("schema") != 1:
        errs.append("questions.json: schema must be 1")
    qs = obj.get("questions")
    if not isinstance(qs, list) or not qs:
        errs.append("questions.json: 'questions' must be a non-empty array")
        return errs
    seen = set()
    for i, q in enumerate(qs):
        if not isinstance(q, dict):
            errs.append(f"questions[{i}]: must be an object with id/text")
            continue
        qid, text = q.get("id"), q.get("text")
        if not isinstance(qid, str) or not QID_RE.match(qid):
            errs.append(f"questions[{i}]: id must match Q<number>, got {qid!r}")
        elif qid in seen:
            errs.append(f"questions[{i}]: duplicate id {qid}")
        else:
            seen.add(qid)
        if not isinstance(text, str) or not text.strip():
            errs.append(f"questions[{i}]: text must be a non-empty string")
    return errs


def validate_model(obj, known_qids, path="model") -> list[str]:
    errs: list[str] = []
    if not isinstance(obj, dict):
        return [f"{path}: must be a JSON object"]
    for key in ("id", "name", "hf_model", "release", "endpoint", "serving", "run", "results"):
        if key not in obj:
            errs.append(f"{path}: missing '{key}'")
    if errs:
        return errs
    rel = obj["release"]
    if rel is not None and not (isinstance(rel, str) and RELEASE_RE.match(rel)):
        errs.append(f"{path}: 'release' must be a 'YYYY-MM' month string or null, got {rel!r}")
    res = obj["results"]
    if not isinstance(res, list):
        return [f"{path}: results must be an array"]
    seen = set()
    for i, r in enumerate(res):
        if not isinstance(r, dict):
            errs.append(f"{path}: results[{i}] must be an object")
            continue
        qid = r.get("question_id")
        if qid not in known_qids:
            errs.append(f"{path}: results[{i}] unknown question_id {qid!r}")
        elif qid in seen:
            errs.append(f"{path}: duplicate result for {qid}")
        else:
            seen.add(qid)
        if not isinstance(r.get("answer"), str) or not r.get("answer"):
            errs.append(f"{path}: results[{i}] empty/missing answer")
        for num in ("latency_ms", "prompt_tokens", "completion_tokens", "tok_s"):
            v = r.get(num)
            if v is not None and (not isinstance(v, (int, float)) or v < 0):
                errs.append(f"{path}: results[{i}].{num} must be a non-negative number")
    return errs


def validate_repo(root: Path) -> list[str]:
    root = Path(root)
    errs: list[str] = []
    qpath = root / "data/questions.json"
    try:
        qobj = _load(qpath)
    except Exception as e:  # noqa: BLE001
        return [f"cannot read {qpath}: {e}"]
    qerrs = validate_questions(qobj)
    errs += qerrs
    qids = {q["id"] for q in qobj.get("questions", []) if isinstance(q, dict) and "id" in q}

    mpath = root / "data/manifest.json"
    try:
        mobj = _load(mpath)
    except Exception as e:  # noqa: BLE001
        return errs + [f"cannot read {mpath}: {e}"]
    if not isinstance(mobj, dict) or mobj.get("schema") != 1:
        errs.append("manifest.json: must be an object with schema 1")
    models = mobj.get("models") if isinstance(mobj, dict) else None
    if not isinstance(models, list) or not models:
        errs.append("manifest.json: 'models' must be a non-empty array")
        return errs
    seen_ids = set()
    for i, m in enumerate(models):
        if not isinstance(m, dict) or not m.get("id") or not m.get("file"):
            errs.append(f"manifest.models[{i}]: needs id and file")
            continue
        if m["id"] in seen_ids:
            errs.append(f"manifest.models[{i}]: duplicate model id {m['id']}")
        seen_ids.add(m["id"])
        fp = root / m["file"]
        if not fp.is_file():
            errs.append(f"manifest.models[{i}]: missing file {m['file']}")
            continue
        try:
            mobj2 = _load(fp)
        except Exception as e:  # noqa: BLE001
            errs.append(f"{m['file']}: cannot parse JSON: {e}")
            continue
        errs += validate_model(mobj2, qids, path=m["file"])
        if isinstance(mobj2, dict) and mobj2.get("id") != m["id"]:
            errs.append(f"{m['file']}: id {mobj2.get('id')!r} != manifest id {m['id']!r}")
    return errs


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]) if argv else Path(__file__).resolve().parent.parent
    errs = validate_repo(root)
    if errs:
        print("validation FAILED:", file=sys.stderr)
        for e in errs:
            print(" -", e, file=sys.stderr)
        return 1
    print(f"validation OK ({root})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
