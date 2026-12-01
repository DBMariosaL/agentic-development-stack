# Sources for the 6.2 update

Checked on 2026-12-01. Open the source for the relevant product and model when giving time-sensitive advice.

| Decision | Primary evidence |
| --- | --- |
| Choose an explicit model, or compare candidates where choice is open | [Astra card](https://developers.openai.com/api/docs/models/gpt-6.2-astra), [Sol card](https://developers.openai.com/api/docs/models/gpt-6.2-sol), [model selection](https://developers.openai.com/api/docs/guides/model-selection) |
| Identify shared guidance, Astra writing tendencies, supported endpoints and migration changes | [GPT-6.2 guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra), [release announcement](https://openai.com/index/introducing-gpt-6-2-astra-sol/) |
| Preserve reasoning history, prefix reuse and instruction placement | [Reasoning](https://developers.openai.com/api/docs/guides/reasoning), [prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) |
| Evaluate actual downstream outcomes on representative cases | [Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices) |
| Check tool results, streaming and response contracts | [Async tools](https://developers.openai.com/api/docs/guides/async-tool-calling), [mid-turn steering](https://developers.openai.com/api/docs/guides/steering), [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs) |
| Check a subscription or host setting | [ChatGPT Work and Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex) |

The release describes vendor evaluations. They establish neither a benefit from this optimizer nor a universal model ranking on a user's workload.

## Refreshing the skill

Verify both model IDs and the exact release guide. Identify which earlier workarounds still address observed failures. Update [current-model.md](current-model.md) for prompt decisions and [model-configuration.md](model-configuration.md) for API behavior. Keep explicit older targets usable.

Run the [evaluation playbook](evaluation-playbook.md) on the model that will consume each generated prompt. Maintain the existing skill name and invocation for callers. Consider separate skills if user intent or required workflows diverge enough to change discovery; a difference in price or one model-specific example alone can be handled within this skill.
