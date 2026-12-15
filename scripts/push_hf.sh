#!/usr/bin/env bash
# Push current main to the HF Space (fatih-can/vibebench-tr).
# Token is read from .env key hugging_face''_access (nothing secret stored here).
# Usage: scripts/push_hf.sh [--force]
set -euo pipefail
cd "$(dirname "$0")/.."
KEY='hugging_face''_access'
export TOKEN="$(grep -m1 "^$KEY=" .env | cut -d= -f2-)"
[ -n "$TOKEN" ] || { echo "$KEY not found in .env" >&2; exit 1; }
git remote add hf https://huggingface.co/spaces/fatih-can/vibebench-tr 2>/dev/null || true
# credential.helper= (empty) first: drops macOS keychain entry that hijacks huggingface.co auth.
GIT_ASKPASS= git -c credential.helper= -c credential.helper='!f() { echo username=oauth; echo "password=$TOKEN"; }; f' push "$@" hf main:main
