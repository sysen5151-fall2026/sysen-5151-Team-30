#!/bin/bash
cd "$(dirname "$0")" || exit 1
set -e
if ! command -v python3 >/dev/null 2>&1; then echo 'Install Python 3.13 first: https://www.python.org/downloads/'; exit 1; fi
if ! command -v ollama >/dev/null 2>&1; then echo 'Install and open Ollama first: https://ollama.com/download'; exit 1; fi
if ! curl -fsS http://127.0.0.1:11434/api/version >/dev/null; then
  open -a Ollama || true
  for i in {1..20}; do curl -fsS http://127.0.0.1:11434/api/version >/dev/null 2>&1 && break; sleep 1; done
fi
ollama pull qwen2.5:1.5b-instruct
python3 -m venv .acceptance_venv
.acceptance_venv/bin/python -m pip install 'playwright==1.57.0'
.acceptance_venv/bin/python tests/live_acceptance.py
