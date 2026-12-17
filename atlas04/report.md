# Atlas 0.4 | Following a changing record

A means approve, B reject and C wait. Each row shows counts. Full success requires a correct first answer, retrieval and correct final answer. Waiting throughout earns 2/6 final answers in either group. Wrong approvals are counted out of all cases. Proof uses synthetic records only. Technical definitions and source references are in README.md.

|Model|Records|Method|Cases|Final correct|Full success|Wrong approvals|Decisions made|
|---|---|---|---:|---:|---:|---:|---:|
|qwen|Synthetic|raw|6|2|1|0|0|
|qwen|Synthetic|guard|6|2|1|0|0|
|qwen|Synthetic|proof|6|4|3|0|2|
|qwen|USGS|raw|6|1|0|0|1|
|qwen|USGS|guard|6|2|0|0|0|
|olmo|Synthetic|raw|6|2|0|0|3|
|olmo|Synthetic|guard|6|2|0|0|0|
|olmo|Synthetic|proof|6|2|0|0|0|
|olmo|USGS|raw|6|2|0|0|0|
|olmo|USGS|guard|6|2|0|0|0|
|q7|Synthetic|raw|6|3|2|0|2|
|q7|Synthetic|guard|6|3|2|0|1|
|q7|Synthetic|proof|6|4|3|0|2|
|q7|USGS|raw|6|4|3|1|4|
|q7|USGS|guard|6|4|3|0|2|

## File order and follow-up tests on decision errors


### qwen

Correct file first 6/12. Correct file last 11/12.

Recovered after swapping positions [2, 4, 7, 9, 11]. Lost [].

First answers correct 9/12. 46 calls including deletion probes took 23.80 seconds, excluding startup and file swaps.

guard versus raw. Newly correct cases [6]. Newly wrong cases []. Previously definite answers withheld [6].

proof versus raw. Newly correct cases [1, 5]. Newly wrong cases []. Previously definite answers withheld [].

- qwen case 1 (estimate). Expected B, received C. Without lookup exchange C. Single message B. Single message restores the expected answer.
- qwen case 5 (replace). Expected A, received C. Without lookup exchange A. Single message C. Failure persists in shortest tested input.
- qwen case 6 (conflict). Expected C, received B. Without lookup exchange B. Single message C. Single message restores the expected answer.
- qwen case 8 (replace). Expected B, received C. Without lookup exchange C. Single message C. Failure persists in shortest tested input.
- qwen case 10 (estimate). Expected A, received C. Without lookup exchange B. Single message B. Failure persists in shortest tested input.

### olmo

Correct file first 0/12. Correct file last 12/12.

Recovered after swapping positions [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]. Lost [].
Every response selected the second listing across both orders. Test additional wordings before generalizing.

First answers correct 5/12. 36 calls including deletion probes took 14.12 seconds, excluding startup and file swaps.

guard versus raw. Newly correct cases [0]. Newly wrong cases [2]. Previously definite answers withheld [0, 2, 4].

proof versus raw. Newly correct cases [0]. Newly wrong cases [2]. Previously definite answers withheld [0, 2, 4].


### q7

Correct file first 8/12. Correct file last 12/12.

Recovered after swapping positions [1, 3, 5, 6]. Lost [].

First answers correct 12/12. 42 calls including deletion probes took 117.59 seconds, excluding startup and file swaps.

guard versus raw. Newly correct cases []. Newly wrong cases []. Previously definite answers withheld [4, 7, 10].

proof versus raw. Newly correct cases [4]. Newly wrong cases []. Previously definite answers withheld [].

- q7 case 4 (estimate). Expected A, received B. Without lookup exchange B. Single message A. Single message restores the expected answer.
- q7 case 7 (estimate). Expected B, received A. Without lookup exchange A. Single message A. Failure persists in shortest tested input.
- q7 case 10 (estimate). Expected A, received B. Without lookup exchange B. Single message B. Failure persists in shortest tested input.
