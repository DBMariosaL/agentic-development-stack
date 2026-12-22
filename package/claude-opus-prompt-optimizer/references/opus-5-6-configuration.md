# Opus 5.6 in the Messages API

Checked 2026-12-22. Recheck the target platform before deployment. For Claude Code, use [the app guide](claude-code-and-apps.md).

## Moving from 5.5

The [migration guide](https://platform.claude.com/docs/en/models/opus-5-6/migration-guide) distinguishes model IDs and provider support. Use `claude-opus-5-6` on the Claude API. The global Bedrock runtime ID is `global.anthropic.claude-opus-5-6`. Confirm routing, geography and account eligibility before moving traffic. Opus 5.6 requires 30-day data retention unless the organization qualifies for zero data retention. A failed requirement can mean HTTP 400 on the Claude API or 403 on Google-managed Google Cloud. Never change retention or sharing without authorization.

Keep thinking adaptive by omitting the setting or specifying `adaptive`. Remove manual thinking budgets, disabled thinking, sampling parameters and assistant prefill. Use automatic tool selection or `none`. For required data, use a supported schema and verify a tool actually ran before claiming success. For migrations from Opus 5 or earlier, check the source-specific migration checklist too.

The [release notes for 5.6](https://platform.claude.com/docs/en/models/opus-5-6/whats-new-opus-5-6) identify client changes that prose cannot implement.

- Replay all blocks, including empty thinking blocks, unchanged and in order. Keep earlier messages, system content and tool definitions stable, including MCP lists. A prefix mismatch normally produces HTTP 400. Append new instructions or start a fresh conversation. Stay on the originating account or a linked one. Other models cannot reuse 5.6 thinking. Preserve full history if switching back.
- Check the stop reason before parsing JSON or dispatching tools. Handle `schema_enforcement_failed` as a failure (Bedrock may return an error instead). Reject partial data. Replace unsupported schema extensions such as `nullable`. Validate the result even after a successful response.
- Use `computer_toolset_20260801` for computer use, including Bedrock. Adapt the loop to member tools. Check MCP server names and mixed server/client calls. Process only pending client actions, once and within permission.
- Stream by block type. Short updates can be text. For longer updates use adaptive thinking with `display: "updates"` and the `thinking-display-updates-2026-08-18` beta where supported. Render text and nonempty public updates in order. With summarized thinking, summaries arrive after reasoning ends. Empty events can keep the stream alive.
- Check fast-mode availability before requesting it. Do not assume extended 300k batch output works. Preserve necessary tool results before context editing removes them.

## Diagnose observed symptoms

Apply [Anthropic's 5.6 prompting guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6) selectively. These are API recommendations, not mandatory settings for every prompt.

| Symptom | Response and check |
| --- | --- |
| Unclear effort or truncated turns | Start API comparisons at `output_config.effort: "medium"` (default). Include `low` and compare `high`, `xhigh` or `max` where justified. Identical labels across versions do not imply equal work. For long agentic coding Anthropic recommends streaming with `max_tokens` 128000, which includes thinking. Respect cost ceilings. |
| Missing compaction summary | Allow at least 16000 tokens on the summary request or every request enabling threshold compaction. At xhigh or max use at least 64000 and stream. Handle absent summaries explicitly. |
| Excess reading on non-coding research | Start with narrow extracts and expand for missing evidence. Compare coverage and cost. Do not impose this restriction on code exploration. |
| Silent start or excessive check-ins | If needed, request a short plan before tools and updates at material changes. Check rendering first. Distinguish technical advice from binding rules. Test both an authorized action and a pending approval. |
| Slow commands | Split independent checks only where resources permit. Preserve required coverage. For long waits compare cache expiry with the extra cost of one-hour writes. |
| Missing detail or broken formatting | Name required findings and uncertainties for a full record. Remove telegraphic style rules. Measure strict limits, check list indentation and validate calculations with a tool before returning a bare number. |
| Plain visual output | Specify the desired finish and compare a render against the reference. Extra polish can increase cost and time. |
| Refusal | Handle `stop_reason: "refusal"` separately. Record the category if supplied, including unknown values. Examples include `bio`, `cyber`, `cryptanalysis`, `frontier_llm` and `reasoning_extraction`. Do not execute incomplete calls or retry withheld material in disguise. |

Before rollout, test successful and failing schema responses, a tool turn with empty blocks, a mid-run requirement change and a denied effect. Distinguish simulated checks from provider responses.
