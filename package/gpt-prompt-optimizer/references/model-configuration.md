# Configure GPT-6.3 Astra

OpenAI API guidance checked 2026-12-12. For Codex and Work use [host settings](codex-usage-efficiency.md). An effort label in a client does not establish API support.

## Migrate from GPT-6.2 Astra

Change `gpt-6.2-astra` to `gpt-6.3-astra` only when migration is requested. Preserve the prompt, tools and compatible effort for a first comparison. GPT-6.3 Astra supports neither Pro nor Ultrafast. Remove `reasoning.mode` if set to `"pro"`. For an existing `"ultrafast"` tier, use the appropriate update below. [Migration guide](https://developers.openai.com/api/docs/guides/latest-model)

| Surface | Update |
| --- | --- |
| Responses | Set `service_tier` to `"fast"` if authorized or omit it to inherit project settings. To require Standard, set `"default"`. |
| Agents, saved agent | Set `model` and `service_tier` together, using `"fast"` or `"auto"`. Only new sessions inherit this change. |
| Agents, existing session | Set `agent.model` and `agent.service_tier` together, using `"fast"` or JSON `null` for automatic selection. |

Omitting the tier in either Agents update retains Ultrafast and the update fails. Check cost, latency, retention and residency requirements before selecting a replacement. [Responses request](https://developers.openai.com/api/reference/resources/responses/methods/create/)

Example for an authorized Responses migration from Pro with fixed high effort and Ultrafast to Standard processing. The original input is retained.

```json
{
  "model": "gpt-6.3-astra",
  "reasoning": { "effort": "high" },
  "service_tier": "default",
  "input": "Which acceptance criteria remain unverified?"
}
```

## Shared checks for Astra 6.3, Astra 6.2 and Sol 6.2

- For fixed effort, use `low`, `medium`, `high`, `xhigh` or `max`. Map legacy `none` or `minimal` to `low`. Use `reasoning.effort` in Responses or `reasoning_effort` in Chat Completions. For Responses, adjust `text.verbosity` separately for the usual level of detail. Put mandatory content, structure and length in the prompt. [Deployment checklist](https://developers.openai.com/api/docs/guides/deployment-checklist)
- Use Responses for tool calling. Omit `temperature`, `top_p` and `top_logprobs`. Remove Chat Completions `logprobs` and Responses `message.output_text.logprobs` from `include`. Do not use [Flex](https://developers.openai.com/api/docs/guides/flex-processing). Use [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs) for parsed responses and function schemas for tool arguments. Validate meaning, missing evidence, refusals and incomplete results in the application.
- Put reusable policy in an initial developer message in `input` and task data in a user message. Top-level `instructions` appear after `input` and apply to this request. When migrating from GPT-5.5 or earlier, replace `prompt_cache_retention` with `prompt_cache_options` containing `{"ttl":"30m"}`. Preserve the cache key if supplied. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) · [Legacy migration](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra#migration-quickstart)

## Optional GPT-6.3 Astra capabilities in Responses

- [Persistent reasoning](https://developers.openai.com/api/docs/guides/persistent-reasoning) is a beta for work with a testable goal and room for repeated attempts. Check time and cost authorization first. Set `reasoning.experimental.persistent.deadline` to `"24h"` (currently the only value), include the hosted `clock` tool and omit `reasoning.effort`. The deadline is an upper bound. Do not automatically replace Pro with this mode.
- [Audio](https://developers.openai.com/api/docs/guides/audio-understanding) can be provided as `input_audio`. [Video](https://developers.openai.com/api/docs/guides/tools-video-understanding) uses `input_video_reference` with `video_read`. Verify available inputs, tool execution and permission to transfer data. Ask for timestamps and limitations where relevant. The host may expose only a transcript or sampled frames.

## Continuing a conversation

Keep earlier messages and tool records immutable. Append corrections. Editing the prefix can discard saved reasoning. For stateless replay, preserve prior output items in order, including required encrypted reasoning items. For a handoff, also give the next worker the decision, supporting evidence, unresolved work and action boundaries.

For async functions the host must run the job, track it and deliver its result with the original `call_id`. A pending handle proves submission only. Mid-turn steering through Responses WebSockets can change subsequent work. Check in-flight effects before retrying an action. [Async tools](https://developers.openai.com/api/docs/guides/async-tool-calling) · [Steering](https://developers.openai.com/api/docs/guides/steering)

For standard single-agent Responses, place `configuration_update` before the next user message and leave request-level effort unchanged. The [reasoning](https://developers.openai.com/api/docs/guides/reasoning#change-reasoning-mid-conversation) and [compaction](https://developers.openai.com/api/docs/guides/compaction) guides document automatic compaction via `context_management` with updates. Replay the fresh update after the compaction item. The deployment checklist still warns against that combination. Verify the target integration before relying on it. Automatic truncation and standalone `/responses/compact` reject histories containing updates.
