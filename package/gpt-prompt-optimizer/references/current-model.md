# Choosing between GPT-6.2 Astra and Sol

Maintained targets, checked 2026-12-01: **GPT-6.2 Astra** (`gpt-6.2-astra`) and **GPT-6.2 Sol** (`gpt-6.2-sol`). An explicit target, including an older model, takes precedence. A request to rewrite a prompt does not authorize changing the deployment. For a portable rewrite, keep the prompt portable.

| Situation when the user delegates model choice | Starting point to evaluate |
| --- | --- |
| Routine coding, classification, repeated transformations or a throughput-sensitive queue | Sol. Measure acceptable results per unit of time or cost on the real task. |
| Difficult engineering decisions, conflicting evidence, or expensive mistakes across a long project | Astra. Test the cases where the stronger reasoning is expected to matter. |
| Mixed workload | Keep the working model for each class. Try both on the difficult boundary cases before adding routing or escalation. |

These are selection heuristics. OpenAI positions Sol for everyday work and Astra for its hardest projects. The provider publishes shared prompting guidance for the family. [Sol model card](https://developers.openai.com/api/docs/models/gpt-6.2-sol) · [Astra model card](https://developers.openai.com/api/docs/models/gpt-6.2-astra) · [Family guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra)

## Change the prompt at the point of failure

- **A handoff loses context or adds a connection the source never made.** The 6.2 guide describes more concise default writing on Astra. Revisit inherited brevity rules. For either model, tell the worker which terms an incoming reader needs explained. When a status and a reference appear side by side, keep them separate unless the source identifies what the status applies to. Preserve genuine length limits.
- **A long task ends with a proposal.** Specify which authorized action finishes the work and what observation proves it. If the job is review-only or ends at a user checkpoint, preserve that endpoint. If an answer is pending, continue independent work only when the host allows it.
- **A repeated Sol task is costly or inconsistent.** Start with the same task contract. Define the decision boundary and output shape. Try one example from either side of an observed ambiguity before adding procedures or increasing effort. This is an experiment, not a documented Sol-specific deficit.
- **A coding or visual deliverable drifts.** Give the existing interface or visual reference, the required change and one relevant check against the final artifact. Supply only tools the host actually exposes.

Keep a variant only if it improves the target workload without breaking previously passing behavior. Preserve one entry point while the two models share intent, workflow and output contracts. For API work consult [model-configuration.md](model-configuration.md).
