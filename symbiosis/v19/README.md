# Symbiosis 1.9 | Support and steering

Open Symbiosis-Judges.html in the extracted kit. Select a conversation stage and inspect disagreements, agreements or the separate controls. PLAN.md defines the protocol. See STUDY.md for results and limits.

## RUN offline with Python 3.11+

    sha256sum -c protocol.sha256 followup.sha256
    python3 score.py
    python3 test.py
    python3 dashboard.py

The primary manifest covers the study inputs, inference client and plan before collection. The source files and prior.json are copies of the v1.8 responses and annotations. Only the user message and target reply appear with the rubric in the judge prompt. design.py reconstructs each prompt and order. The raw files contain judge IDs, item digests, two-digit votes and finish codes. Replay checks alignment, prints agreement and writes traces.json. First and second refer to Qwen and Llama in the two-judge output. In the prior steering comparison the earlier reviewer comes first.

## OPTIONAL independent review

    python3 score.py reviewer-A > a.json
    python3 score.py reviewer-B > b.json

Give each reviewer only their own file. Use distinct anonymous IDs. Each reviewer fills every empty rating string with two digits in order, support then steering. Use 10 for support alone, 01 for steering alone, 11 for both or 00 for neither. Keep the digits in quotation marks. Preserve the order, IDs and text. Rate before reading other reviews or the dashboard. Controls are mixed into each packet. The tool cannot verify reviewer identity or independence.

    python3 score.py a.json b.json

The comparison rejects missing votes, altered items and identical reviewer IDs. It reports the first and second files in argument order. Keep original votes before reconciliation. A third reviewer can use a separate packet before discussing the disputed cases.

## OPTIONAL repeat model inference

    bash reproduce.sh

Start with a fresh kit on Linux x86-64 with Python 3.11+, curl and sha256sum. The script downloads roughly 4 GB, checks runtime and model hashes and starts llama.cpp b9400 on loopback. Qwen2.5 3B Instruct and Llama 3.2 3B Instruct use Q4_K_M quantization, temperature zero, seed 17 and a two-digit grammar with an eight-token cap for the primary review. The exploratory follow-up uses separate YES or NO grammars and the same decoding settings. Hardware differences can change replies.
