#!/bin/bash
# RUN from a fresh extracted folder on Linux x86_64. Requires Python 3.11+, curl and sha256sum.
set -eu
mkdir replay
cp design.py items.txt run.py analyze.py replay/
cd replay
python3 design.py
curl -fsSL --retry 3 https://github.com/ggml-org/llama.cpp/releases/download/b9400/llama-b9400-bin-ubuntu-x64.tar.gz -o runtime.tar.gz
echo '48a6e10175d3152ee76dc8c7a9c591a72700addc8b833c118621227909541a89  runtime.tar.gz' | sha256sum -c
tar xzf runtime.tar.gz
for s in 0.5 1.5;do
 curl -fsSL --retry 3 "https://huggingface.co/Qwen/Qwen2.5-${s}B-Instruct-GGUF/resolve/main/qwen2.5-${s}b-instruct-q4_k_m.gguf" -o "$s.gguf"
 python3 run.py "$s" "$s.gguf" ./llama-b9400/llama-server
done
python3 analyze.py
