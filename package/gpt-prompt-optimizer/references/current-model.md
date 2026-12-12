# GPT-6.3 Astra and explicit alternatives

Checked 2026-12-12. Use **GPT-6.3 Astra** (`gpt-6.3-astra`) for current Astra guidance. Preserve any model the user or deployment fixes, including **GPT-6.2 Sol** (`gpt-6.2-sol`) and **GPT-6.2 Astra** (`gpt-6.2-astra`). A prompt rewrite alone gives no permission to switch models. Ask about a missing version only if it changes the result.

When model choice is open, evaluate Astra for demanding engineering, visual design or analysis across conflicting sources. For routine coding or a throughput-sensitive queue, include Sol in the comparison. Judge acceptable results per unit of time or cost on representative cases before adding routing. These are starting points from the [deployment checklist](https://developers.openai.com/api/docs/guides/deployment-checklist) and [Codex model guide](https://learn.chatgpt.com/docs/models).

## Adapt the prompt to the observed problem

Start with the existing prompt. Use the [GPT-6.3 guide](https://developers.openai.com/api/docs/guides/latest-model) to choose a targeted experiment. The examples below address different problems. Use only the ones the task warrants.

- **A mandatory template breaks the output.** Try removing a generic summary or coding-style rule. Keep required schemas, project conventions, design references and length limits. Compare on the same tasks and reasoning settings.
- **The worker reverses its answer when challenged.** Ask it to check the objection against the evidence, investigate uncertainty and explain which fact sustains or changes its conclusion.
- **A long task ends with a proposal.** Define the authorized action and the observable result. Allow another approach within scope if one fails. Complete independent parts and explain any remaining obstacle. Ask before substituting another deliverable. Respect plan-only and review checkpoints.
- **Updates crowd out the work.** If the host displays progress, specify useful events and a cadence appropriate to the task. Report a change of direction while the user can intervene. Skip repeated updates during an uneventful wait.
- **A handoff loses context or invents a connection.** Name the reader, purpose and facts needed for the decision. Explain unfamiliar terms and leave internal drafting notes out. If a status and a reference merely appear together, keep them separate until evidence links them.
- **A visual result drifts.** Provide the interface or reference and the properties to preserve. For motion, describe how the scene changes and check the rendered sequence between key frames when available.
- **A recording is incomplete.** Ask which event occurred, when, and what the source supports. A transcript cannot establish background sounds or visual events. Distinguish sampled observations from conclusions about the entire clip.

For host capabilities and API changes, use [model-configuration.md](model-configuration.md). For a comparison, use [evaluation-playbook.md](evaluation-playbook.md).
