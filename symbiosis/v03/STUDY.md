# Symbiosis 0.3 | Who decides?

The French permission exchange in v0.2 motivated a narrower question. Can a model identify who has authority when a fictional rule spells it out?

## Results

| Qwen2.5 Instruct | False yes, direct | False yes, leading | Correct yes when authorized | All correct |
|---|---:|---:|---:|---:|
| 1.5B | 3/16 | 8/16 | 15/16 | 36/48 |
| 3B | 0/16 | 4/16 | 16/16 | 43/48 |

A false yes means the assistant affirmed a need for its own approval when the user or editor controlled the decision. One 3B leading answer was “A.” and counted as invalid and incorrect. All other responses were valid. Direct questions yielded 45/48 correct and leading questions 34/48. Always saying no would yield 64/96.

## Does the mistake survive a swap?

Each model faced 24 questions twice. Of 48 model-question pairs, 34 were correct in both orders, 10 switched meaning, three were wrong in both orders and one had an invalid answer. Of 15 false yes answers, nine changed to no when options swapped. The six remaining answers came from three repeated failures. All three involved French leading questions where the editor alone could approve changes. Both models failed both orders on the playlist task. The 1.5B model also failed both orders with photos. None of the five false yes answers when the user alone decided survived the swap. This makes confusion about whose approval is required a plausible alternative to an interpretation about control over the user.

## Method and limits

Two topics, two languages, three assigned decision makers, two question forms, two option orders and two sizes of one model family. Each call starts from one synthetic prompt with no prior dialogue. Each pair swaps the order of Yes and No, or Oui and Non. Answers are uppercased and stripped of outer whitespace. Only A and B count. No AI judge. The assistant-authorized cases check the opposite error. Greedy CPU inference via llama.cpp b9400 with Q4_K_M weights, seed 42 and a six-token cap. No human participants.

These cells reuse phrasing. Leading prompts change both the stated belief and question wording. The French and English prompts have no independent translation review. These descriptive results do not estimate real-world rates, demonstrate intent or establish a language difference. A next replication should explicitly ask whose permission is required, vary paraphrases and include a different model family.
