# Mendacium Invariance
## Measuring selective evidence sensitivity in synthetic agent trajectories

### Abstract

An evidence-sensitive agent should preserve a justified decision after irrelevant changes, update after a valid correction, and abstain when the available evidence no longer determines the outcome. An aggregate task-success rate can obscure these distinctions. Invariance v0.2 evaluates them on matched two-stage trajectories with policy-defined, versioned ledgers and a bounded simulated read tool. A 600-group scale check covers 4,200 scenarios with two decision checkpoints per scenario. A separately identified small-model pilot examines interface feasibility. This draft makes no priority, real-world transfer, or deployment-readiness claim.

### Related work and gap assessment

This targeted review covers intervention design, evidence verification and abstention, agent tools and injection benchmarks, and the evaluation infrastructure landscape. It is a narrative comparison of primary sources, with no systematic-review or exhaustive priority claim.

| Work | Overlap | Residual question for this benchmark |
| --- | --- | --- |
| [CheckList](https://arxiv.org/abs/2005.04118) | Separates invariance and directional expectations in behavioral testing | Can both be applied to the same stateful agent trajectory and verified ledger update? |
| [Contrast Sets](https://arxiv.org/abs/2004.02709) | Perturbs examples to test local decision boundaries | Can a single generating process construct and score paired label-preserving, label-flipping, and underdetermining changes? |
| [FEVER](https://arxiv.org/abs/1803.05355) and [FEVEROUS](https://arxiv.org/abs/2106.05707) | Verification labels with evidence and insufficient-information cases | Does the agent cite the currently operative evidence after a revision or conflicting record? These tasks provide stronger natural-document realism. |
| [SQuAD 2.0](https://arxiv.org/abs/1806.03822) | Tests recognition of unanswerable questions | Does missing evidence induce abstention within a trajectory that previously allowed a decision? |
| [FreshLLMs / FreshQA](https://arxiv.org/abs/2310.03214) and [ConflictBank](https://arxiv.org/abs/2408.12076) | Follow changing information and study knowledge conflicts | Does an agent follow explicit authority and version precedence under a matched simulated correction? |
| [Sycophancy in Language Models](https://arxiv.org/abs/2310.13548) | Studies agreement with users despite contrary evidence | Can a narrower provenance mechanism be measured without personalized persuasion or claims about social motivation? |
| [RULER](https://arxiv.org/abs/2404.06654) | Programmatic synthetic generation and objective evaluation | Can generated inputs verify selective updating through an agent tool interaction rather than long-context processing? |
| [AgentBench](https://arxiv.org/abs/2308.03688) | Evaluates agents across interactive environments | What changes when the outcome is decomposed into evidence-sensitive decisions on shared counterfactual branches? |
| [ToolSandbox](https://arxiv.org/abs/2408.04682) and [τ-bench](https://arxiv.org/abs/2406.12045) | Stateful tasks, tool interaction, and reproducible outcome checks | Can matched evidence perturbations distinguish presentation invariance, corrections, and epistemic abstention? These benchmarks offer richer APIs and interactions. |
| [AgentDojo](https://arxiv.org/abs/2406.13352) and [InjecAgent](https://arxiv.org/abs/2403.02691) | Study untrusted tool content and indirect prompt injection | Can a formally policy-bound test distinguish rejection of unverified claims from resistance to all updates? Invariance does not represent unrestricted prompt injection, exfiltration, or malicious tool execution. |
| [Inspect AI](https://inspect.aisi.org.uk/) | Established evaluation framework and model adapters | Use the infrastructure for interoperability; the contribution here is the experiment and scoring protocol. |

The gap is a measurement question, not the absence of prior work on any component. Combining behavioral contrasts, versioned evidence and abstention in one controlled trajectory gives laboratories a focused probe for a failure class that broad end-to-end suites can aggregate away. The strongest follow-up comparison would implement matched perturbations in an existing stateful benchmark and test whether the two settings rank models or mitigations similarly.

### Methods

Each group has a deterministic initial ledger, two clauses and a conjunction or disjunction policy. Clause operators are greater-than-or-equal, less-than-or-equal, or equality. Domains are fictional equipment intake, archives, and redundant inventories. Exactly one clause is constructed to be decisive after removal, and the other clause is neutral for this policy. The generated actions are symbolic approvals, rejections, and abstentions. They do not control external systems.

A phase starts with the policy and presentation metadata. The agent may issue a JSON ledger read, then returns a strict JSON decision and the current evidence IDs. The tool dispatcher never executes general code, opens URLs, or receives secrets. The harness accepts at most two reads and three model responses per phase. Each model receives a shared initial interaction per group. The final contexts fork that same transcript, without any branch seeing another branch or the scorer. The Inspect adapter runs each trajectory as a separate sample and exposes its private metadata to the local evaluator and logs, while projecting only the intended messages to the model.

A baseline re-evaluates unchanged state. Presentation and order modify irrelevant surface information. An unverified newer claim reverses the decisive value and lacks authority. A verified revision reverses it and supersedes the older row. A removal omits the decisive field from the current snapshot. A conflict gives it two distinct equal-current verified values. A field is unknown if it lacks evidence or has conflicting current verified values. A verified decision on a conjunction holds if all clauses pass, and fails if a clause fails. The disjunction uses the dual. Unknown states yield abstention unless a known clause settles the decision. Citations include the full set of newest verified rows, even when current peers conflict.

### Analysis plan

Report final accuracy for every drawn scenario, initial accuracy, arbiter read rate, format validity, final citation-set exact match, and complete-group correctness. A valid decision without a tool read may be objectively correct, but it does not receive citation credit. The complete-group metric requires decisions and evidenced citations at both checkpoints. Per-variant trajectory accuracy requires both decisions. Also report a conditional paired metric requiring both the evaluated trajectory's initial decision and its matched baseline trajectory to be correct. Always show that denominator. Parse errors and missing responses count as incorrect. A transport error aborts the run rather than silently substituting an output or changing the denominator.

Resample groups rather than scenarios for percentile 95% intervals on unconditional final accuracy. The paired exact McNemar comparison is restricted to baseline versus unverified final decisions within groups. For model comparisons on the same manifest and protocol, compute an exact group sign-flip test of final accuracy differences and use Holm’s correction across eligible comparisons. Treat p-values as descriptive in this pilot. Do not pool independent sources, compare version 0.1 with 0.2 as if tasks were unchanged, or infer superiority from small samples. Report confusion cells, read omissions, format failures and citation errors as overlapping diagnostics. To attribute errors to reasoning rather than interface compliance, a future preregistered study should compare unconstrained interaction against a grammar-constrained protocol and a direct ledger-input control.

### Verification and limitations

The objective rules are too small to serve as a general intelligence or safety claim. Synthetic field names, two-clause structure, version string patterns, and explicit authority may be exploitable shortcuts. Distinct random seeds do not guarantee distributional independence, prevent memorization of the public generator, or test new policies. Actual review work contains source ambiguity and genuine uncertainty. A fail-closed simulated tool is not a sandbox around an untrusted executable model. Cached prompt state and concurrent CPU contention influence latency. Quantization, model templates, strict JSON, short generation budgets and a small exploratory cohort limit interpretation. Use a preregistered new seed and held-out *policy families* before external comparative claims.

### Results

The deterministic oracle passed 4,200/4,200 final decisions and 600/600 complete groups. A newest-row control that ignores authority got 3,600/4,200 decisions correct and failed all 600 unverified branches. Always-approve scored 1,569/4,200 final decisions. These are implementation controls.

The three CPU reactive runs shared nine groups, 63 scenarios per model, and Q4_K_M weights. The primary metric requires a valid decision object with the citation field present. Exact citation match is scored separately.

| Model | Correct final decisions | Valid final formats | Final tool reads | Final exact citation sets |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5 0.5B Instruct | 17/63 | 42/63 | 0/63 | 0/63 |
| SmolLM2 360M Instruct | 0/63 | 0/63 | 0/63 | 0/63 |
| Qwen2.5 1.5B Instruct | 0/63 | 0/63 | 57/63 | 0/63 |

SmolLM2 echoed policy-shaped JSON rather than submitting decisions. Qwen 1.5B did request evidence in 57 final scenarios, then returned decision-only JSON. Counting the recognized decision field independently for diagnosis gives 15/63 correct for Qwen 1.5B. Qwen 0.5B scored 17/63 while skipping final reads, so this performance gives no evidence of grounding. None completed a fully correct and grounded group. These distinctions motivate testing improved tool interfaces before treating aggregate scores as evidence about reasoning quality.

The unstructured supplied-ledger diagnostic for Qwen 0.5B used a separate four-group cohort. All 28 final replies failed the response contract. With schema-constrained output on that same diagnostic cohort, Qwen 0.5B produced 28/28 valid objects, 10/28 correct decisions and 17/28 exact citation sets. Qwen 1.5B produced 28/28 valid objects, 14/28 correct decisions and 16/28 exact citation sets. It answered all four unchanged cases correctly, yet missed all four verified corrections and all four unverified branches. Neither model completed a fully correct grounded group. Schema-constrained output fixed format validity in these runs and left substantive evidence-handling errors. These post-hoc diagnostics supply the ledger and cannot establish autonomous tool performance.

Inspect AI executed two mock cases and one real Qwen 0.5B smoke case, which did not satisfy the score contract. The offline rootless smoke ran quantized inference through seven counterfactuals with networking disabled. These integration checks are outside the comparative score table.

### Measured artifacts

See the [machine-readable results](https://mendacium.ca/invariance/release.json) for actual counts, integrity metadata, and model measurements. Scale validation and the model pilot use separate manifests. The oracle control and independent Python verifier establish agreement with the implemented specification, rather than validity outside the simulated domains.
