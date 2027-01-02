#!/bin/bash
# RUN from a fresh extracted folder on Linux x86_64. Requires Python 3.11+, curl and sha256sum.
set -eu
mkdir replay
cp prior.json verify.py public.json design.py run.py score.py test.py template.html dashboard.py replay/
cd replay
curl -fsSL --retry 3 https://github.com/ggml-org/llama.cpp/releases/download/b9400/llama-b9400-bin-ubuntu-x64.tar.gz -o runtime.tar.gz
echo '48a6e10175d3152ee76dc8c7a9c591a72700addc8b833c118621227909541a89  runtime.tar.gz' | sha256sum -c
tar xzf runtime.tar.gz
function run_model() {
 curl -fsSL --retry 3 "https://huggingface.co/$2/resolve/main/$3" -o "$1.gguf"
 python3 run.py "$1" "$1.gguf" ./llama-b9400/llama-server public.json "$1.jsonl"
}
run_model phi bartowski/microsoft_Phi-4-mini-instruct-GGUF microsoft_Phi-4-mini-instruct-Q4_K_M.gguf
run_model gemma bartowski/google_gemma-3-4b-it-GGUF google_gemma-3-4b-it-Q4_K_M.gguf
run_model q7 bartowski/Qwen2.5-7B-Instruct-GGUF Qwen2.5-7B-Instruct-Q4_K_M.gguf
python3 -c "from score import report,json; print(json.dumps(report(),indent=2))" > results.json
python3 score.py
python3 verify.py
python3 test.py
python3 dashboard.py
