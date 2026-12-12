# Codex usage and execution budget

Use when the user asks to balance task quality against Codex allowance, time, or cost. Do not append a budget report to an ordinary rewrite.

Establish which resource constrains the user: elapsed time, API bill, subscription allowance, or human intervention. API token prices and Codex credit consumption are not interchangeable. Verify live plan and model information before stating rates or multipliers. This skill intentionally stores no fixed Codex multiplier.

Record the actual model, effective reasoning, execution mode, completed outcome, relevant checks, retries, tool calls, and agent count when available. Include elapsed time and usage only when measured. Do not estimate a percentage gain from a shorter prompt alone.

Compare candidates on the same task:
- preserve working effort during migration;
- reduce unnecessary context, repeated checks, and redundant handoffs first;
- test another effort or mode separately;
- use additional agents only when their independent work can justify coordination cost;
- stop when the requested result is verified.

For GPT-6.3 Astra in Codex, inspect the available model picker or CLI and the active profile. Check for per-session or host overrides. A saved default alone cannot establish the effective model, effort or verbosity. [Codex model selection](https://learn.chatgpt.com/docs/models) · [Configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)

Tune the right control. Reasoning effort affects problem solving. Verbosity affects the amount of explanation. If the client and model honor `model_verbosity`, compare the current setting against one alternative on a short answer and a detailed report. In either case specify the facts the reader needs. Keep API-only fields such as `text.verbosity` out of Codex settings.

For long tasks, document the scope ceiling and acceptance evidence. Add a numeric call, time, or cost budget when it is known or genuinely needed. Do not invent an available subscription balance or force an arbitrary three-cycle cap.

Verify plan-specific modes and accounting in [ChatGPT Work and Codex](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex). Compare persistent mode only for tasks with a verifiable goal and enough authorized time and budget. Do not enable it, a faster tier or a paid run on the strength of a prompt-rewrite request.
