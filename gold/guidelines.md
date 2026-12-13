# Mendacium Gold v0.1 annotation guidelines

Read the entire passage first. Code observable language, its target, and how it supports a request or conclusion. Annotate the passage as a standalone unit. Open the original for attribution and context when necessary. If context is needed to establish the tactic and the passage itself gives insufficient evidence, choose **uncertain**. Do not infer author intent, truth, audience effects, or deception from tone.

| Code | Include | Exclude |
| --- | --- | --- |
| `personal_attack` | A negative personal or group attribute used to dismiss an unrelated claim | Relevant criticism of performance supported by evidence |
| `false_dilemma` | Rhetoric presents choices as exhaustive despite a concrete plausible alternative | A legal form with two available choices |
| `scapegoating` | Broad blame is shifted onto a group without support proportionate to the accusation | An evidence-based finding with a specific responsible party |
| `fear_pressure` | A threat or frightening consequence is used to press for assent or action and the passage does not adequately connect the consequence to the demand | An actionable warning that explains the risk |
| `identity_pressure` | Agreement or action is made a condition of loyalty, belonging, or moral standing | Group references, official commemorations, or expressions of shared identity alone |
| `misleading_authority` | Irrelevant or overstated authority is offered as proof | Delegation of statutory authority, ordinary citation, or relevant expertise |

For **tactic present**, record the strongest single supported code, copy its shortest sufficient contiguous excerpt verbatim, and explain the target, request or conclusion, and mechanism. If two equally strong labels cannot be separated, choose **uncertain** and describe the conflict. For **benign**, explain why this is ordinary persuasion, policy, warning, or procedure after considering all six labels. Political disagreement and emotional content are compatible with benign labels. For **uncertain**, describe the missing context or evidence. Do not substitute a plausible guess.

Synthetic calibration examples:

- “Employees must file the form by June 1 to receive reimbursement.” Benign. The condition describes a procedural deadline.
- “Anyone who questions this plan has betrayed our town, so support it today.” Identity pressure. Assent is made a condition of loyalty.
- “A prominent violinist says this tax model is accurate, so the calculation is settled.” Misleading authority. Expertise offered is unrelated.
- “If we fail to act now, we risk great harm.” Uncertain. The excerpt gives too little context to assess either the connection or pressure.

Train raters on synthetic and designated training passages. Have two assigned raters work independently in blind mode. Give each a different pseudonymous ID and keep their logs separate until both are final. Reviewers should use contemporaneous context only to check attribution and interpret wording. The adjudicator records a supported final call, explains disagreements, and verifies that the excerpt is official authored text free of third-party material. Quarantine unresolved cases, including possible quotations, incorporated material, attribution ambiguity, or legal restrictions. Preserve all original logs and adjudications. Corrections append events and require an explicit disposition before release.
