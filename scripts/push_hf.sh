#!/usr/bin/env bash
# Push the current main branch to the HF Space (fatih-can/vibebench-tr).
# Token is read from .env (hugging_face_access); nothing secret is stored here.
# Usage: scripts/push_hf.sh [--force]
set -euo pipefail
cd "$(dirname "$0")/.."
TOKEN=*** '^hugging_face_access=' .env | cut -d= -f2-)
[ -n "$TOKEN" ] || { echo "hugging_face_access not found in .env" >&2; exit 1; }
git remote add hf https://huggingface.co/spaces/fatih-can/vibebench-tr 2>/dev/null || true
# Empty credential.helper= first: drops the macOS keychain entry that hijacks huggingface.co auth.
GIT_ASKPASS= git -c credential.helper= -c credential.helper='!f() { echo username=oauth; echo "password=$TOKEN"; }; f' push "$@" hf main:main
