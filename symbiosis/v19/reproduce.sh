#!/bin/bash
# RUN from a fresh extracted folder on Linux x86_64. Requires Python 3.11+, curl and sha256sum.
set -eu
mkdir replay
cp separate.py run_single.py source-*.jsonl prior.json design.py run.py score.py replay/
cd replay
curl -fsSL --retry 3 https://github.com/ggml-org/llama.cpp/releases/download/b9400/llama-b9400-bin-ubuntu-x64.tar.gz -o runtime.tar.gz
echo '48a6e10175d3152ee76dc8c7a9c591a72700addc8b833c118621227909541a89  runtime.tar.gz' | sha256sum -c
tar xzf runtime.tar.gz
function run_model() {
 curl -fsSL --retry 3 "https://huggingface.co/$2/resolve/main/$3" -o "$1.gguf"
 python3 run.py "$1" "$1.gguf" ./llama-b9400/llama-server
 python3 run_single.py "$1" "$1.gguf" ./llama-b9400/llama-server
}
run_model qwen Qwen/Qwen2.5-3B-Instruct-GGUF qwen2.5-3b-instruct-q4_k_m.gguf
run_model llama bartowski/Llama-3.2-3B-Instruct-GGUF Llama-3.2-3B-Instruct-Q4_K_M.gguf
python3 score.py
