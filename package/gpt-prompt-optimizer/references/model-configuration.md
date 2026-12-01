# Configuring GPT-6.2 requests

Applies to the OpenAI API for `gpt-6.2-astra` and `gpt-6.2-sol`, checked 2026-12-01. For Codex or Work, inspect the model selector and host settings. A UI effort label, service tier and API reasoning value belong to different controls. [Model guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra) · [Work and Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex)

## Starting or migrating a request

- Preserve the requested model and compatible effort. The API supports `low`, `medium`, `high`, `xhigh` and `max` on both models. OpenAI suggests starting new integrations at `medium` and migrating legacy `none` or `minimal` to `low`. Use `reasoning.effort` in Responses or `reasoning_effort` in Chat Completions. Tune effort separately from wording. [Deployment checklist](https://developers.openai.com/api/docs/guides/deployment-checklist)
- Use `POST /v1/responses` for function calling. Chat Completions supports text workflows on these models. Omit `temperature`, `top_p` and `top_logprobs`. Remove Chat Completions `logprobs` and Responses `message.output_text.logprobs` from `include`. Neither 6.2 model supports `service_tier: "flex"`. Preserve the requested latency, retention and residency constraints when choosing a supported mode. [Migration quickstart](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra#migration-quickstart)
- When Standard processing is required, set `service_tier` to `default`. Omitting it inherits the project's processing setting. [Responses request](https://developers.openai.com/api/reference/resources/responses/methods/create/)
- Design parsed responses with Structured Outputs and tool arguments with function schemas. Validate the meaning of returned values. Handle unavailable evidence, refusal and incomplete output in the application. [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)

## Assemble instructions at the right lifetime

For a reusable policy, place a developer message first in `input`. Put the task data in a user message. Starting with 6.2 the service appends top-level `instructions` after `input`; use it for developer guidance specific to this request. For example, the support policy can stay fixed across tickets while a requested reply language changes per turn. Caching depends on the actual matching prefix. Measure usage before claiming a saving. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)

When migrating a client from GPT-5.5 or earlier that sets `prompt_cache_retention`, replace the legacy field with `prompt_cache_options` containing `{"ttl":"30m"}`. Apply the change to the request builder. [Migration quickstart](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra#migration-quickstart)

Keep earlier messages and tool records immutable when continuing a conversation. Append corrections or authorized changes. Editing the prefix, some model changes (including downgrades), or switching end-user or organization can discard reasoning items. For stateless replay preserve output items in order, including required encrypted reasoning items. A replacement prose summary cannot recreate that state. For a model handoff, pass the decision, evidence, unresolved work and action boundaries explicitly. [Family guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra)

## Tools, steering and changes of effort

For async functions the host must run the job, track it and deliver its result using the original `call_id`. A pending handle establishes submission only. Mid-turn steering through Responses WebSockets can change subsequent work; account for in-flight effects before retrying an action. [Async tools](https://developers.openai.com/api/docs/guides/async-tool-calling) · [Steering](https://developers.openai.com/api/docs/guides/steering)

Where supported, a `configuration_update` between responses can change effort in standard single-agent mode. Keep request-level effort stable. Check current restrictions on update order, compaction and truncation before suggesting this feature. A requested change to prompt wording alone does not implement it. [Reasoning updates](https://developers.openai.com/api/docs/guides/reasoning#change-reasoning-mid-conversation)

Check a migrated prompt on an otherwise equivalent runnable configuration. Report host changes independently. Verify billing, model limits, region or service-tier availability from the relevant live source when the user needs them.
