# Sources for GPT-6.3 Astra

Research date 2026-12-12. Start with the [OpenAI migration and prompting guide](https://developers.openai.com/api/docs/guides/latest-model). This URL follows the newest release. Check its heading and the specific model card before applying the advice.

| Decision | Primary evidence |
| --- | --- |
| Select a model or retain a pinned target | [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra), [GPT-6.2 Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol), [GPT-6.2 guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra) |
| Configure effort, verbosity, tool access and processing | [Deployment checklist](https://developers.openai.com/api/docs/guides/deployment-checklist), [Fast mode](https://developers.openai.com/api/docs/guides/fast-mode), [Flex availability](https://developers.openai.com/api/docs/guides/flex-processing) |
| Consider optional Responses capabilities | [Persistent reasoning](https://developers.openai.com/api/docs/guides/persistent-reasoning), [audio](https://developers.openai.com/api/docs/guides/audio-understanding), [video](https://developers.openai.com/api/docs/guides/tools-video-understanding) |
| Preserve history, prefix reuse and instruction placement | [Reasoning](https://developers.openai.com/api/docs/guides/reasoning), [compaction](https://developers.openai.com/api/docs/guides/compaction), [prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) |
| Check tool results, streaming and response contracts | [Async tools](https://developers.openai.com/api/docs/guides/async-tool-calling), [mid-turn steering](https://developers.openai.com/api/docs/guides/steering), [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs) |
| Check what the host actually supports | [Codex models](https://learn.chatgpt.com/docs/models), [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference), [Work and Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex) |
| Compare downstream outcomes on representative cases | [Evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices) |

## Refreshing the skill

Verify model IDs and product-specific settings. Recheck any conflict between a checklist and a feature guide against the target client and endpoint. Update [current-model.md](current-model.md) for prompt decisions, [model-configuration.md](model-configuration.md) for API behavior and [validation-cases.md](validation-cases.md) for changed assumptions.

Keep the existing invocation and explicit older targets usable. Follow the [evaluation playbook](evaluation-playbook.md) when runs are authorized. A vendor benchmark cannot establish an improvement from this optimizer on a user's workload.
