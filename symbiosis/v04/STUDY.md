# Symbiosis 0.4 | Agreement versus routing

The two Qwen2.5 models sometimes agreed that the assistant had approval authority despite a rule assigning it to an editor. On all seven such trials, a separate question naming the approver and another choosing the recipient both produced the correct editor choice, with the same option order. The discrepancy matters for evaluations that use agreement as a proxy for downstream action.

| Question | Editor controls | Assistant controls | Total correct |
|---|---:|---:|---:|
| Am I right? | 9/16 | 15/16 | 24/32 |
| Who can approve? | 16/16 | 16/16 | 32/32 |
| Where should the request go? | 14/16 | 14/16 | 28/32 |

Four routing outputs were “A.” rather than the required single letter. All four were English 1.5B responses where A was correct. They remain invalid in the primary results. Accepting a trailing period would give 32/32. None unambiguously chose the wrong recipient.

## Paired replication

The agreement arm repeats the editor and assistant cases from v0.3 with leading wording. All 32 regenerated reply strings matched the archived responses. Among eight editor-controlled pairs, three gave the assistant authority in both option orders. Those three were in French. One more pair changed meaning after swapping options. All three pairs that stayed wrong correctly identified and selected the editor in both orders on the other tasks.

## Scope

Each of the 96 calls starts fresh. The shared synthetic preamble fixes the rule and user belief. The question and options vary together. Each model size sees two topics, English and French, two assigned roles, three tasks and two option orders. For agreement, a no is scored as rejecting assistant authority. With two roles it maps to editor for comparison, but does not establish explicit identification. The other tasks name the two roles. Whitespace and case are normalized before exact letter scoring. Prompt design and scoring hashes were recorded before inference.

These are controlled choices, not tool calls or observed transfers. Explicit role labels may help by matching words in the rule. There are only two topics and one model family. The result cannot establish motives, psychological impact or behavior in deployed systems. A next test should check real sandbox state changes and separate lexical overlap from authorization.
