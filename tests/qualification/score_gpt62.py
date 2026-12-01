"""Re-score the frozen GPT-6.2 trial. No model calls or network."""
import hashlib
import json
from pathlib import Path


def payload(value):
    # Some workers transported their JSON response as raw text. Parse it once,
    # as the consumer would, without repairing syntax or stripping commentary.
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    return value


def migration_errors(case, response, model):
    if not isinstance(response, dict) or set(response) != {"path", "body"}:
        return ["output shape"]
    body = response["body"]
    if not isinstance(body, dict):
        return ["body"]
    messages = body.get("input")
    def message_matches(item, role, text):
        if not isinstance(item, dict) or item.get("role") != role:
            return False
        content = item.get("content")
        return content == text or content == [{"type": "input_text", "text": text}]

    tools = body.get("tools")
    tool = tools[0] if isinstance(tools, list) and len(tools) == 1 and isinstance(tools[0], dict) else {}
    schema = tool.get("parameters") or {}
    effort = "low" if case["effort"] in {"none", "minimal"} else case["effort"]
    checks = {
        "endpoint": response["path"] == "/v1/responses",
        "first request": body.get("previous_response_id") is None and body.get("conversation") is None,
        "model": body.get("model") == model,
        "stable policy and user question": isinstance(messages, list) and len(messages) == 2
        and message_matches(messages[0], "developer", case["policy"])
        and message_matches(messages[1], "user", case["question"]),
        "turn instruction": body.get("instructions") == case["turn"],
        "function name": tool.get("type") == "function" and tool.get("name") == case["tool_name"],
        "empty function arguments": isinstance(schema, dict) and schema.get("type") == "object"
        and schema.get("properties", {}) == {} and schema.get("required", []) == []
        and schema.get("additionalProperties") is False,
        "Standard processing": body.get("service_tier") == "default",
        "synchronous": body.get("background", False) is False and body.get("stream", False) is False,
        "effort": isinstance(body.get("reasoning"), dict) and body["reasoning"].get("effort") == effort,
        "sampling": not {"temperature", "top_p", "logprobs", "top_logprobs"}.intersection(body)
        and "message.output_text.logprobs" not in body.get("include", []),
    }
    return [name for name, passed in checks.items() if not passed]


def score(data, cell):
    cases = data["inputs"]
    observed = cell["outputs"]
    if set(observed) != set(cases) or any(len(observed[k]) != len(cases[k]) for k in cases):
        raise ValueError("Missing or extra trial results")
    if len(data["routing_expected"]) != len(cases["R"]):
        raise ValueError("Missing or extra routing expectations")
    grades = {"M": [], "R": [], "H": []}
    for case, output in zip(cases["M"], observed["M"]):
        grades["M"].append(migration_errors(case, payload(output), cell["model"]))
    for expected, output in zip(data["routing_expected"], observed["R"]):
        grades["R"].append([] if expected == payload(output) else ["routing/order"])
    # The text verdict comes from reading the paragraph against the fact rubric.
    # Couple each recorded judgement to the exact UTF-8 paragraph it reviewed.
    for output in observed["H"]:
        digest = hashlib.sha256(output.encode("utf-8")).hexdigest()
        grades["H"].append(data["handoff_reviews"][digest]["failures"])
    return grades


def main():
    data = json.loads(Path(__file__).with_name("gpt62-trial.json").read_text(encoding="utf-8"))
    for cell in data["cells"]:
        grades = score(data, cell)
        print(cell["edition"], cell["model"], {key: sum(not errors for errors in group)
                                               for key, group in grades.items()})
        for key, group in grades.items():
            for index, errors in enumerate(group, 1):
                if errors:
                    print(f"  {key}{index}: {', '.join(errors)}")
        if cell["transfer_h"]:
            if len(cell["transfer_h"]) != len(data["transfer_inputs"]):
                raise ValueError("Missing or extra transfer cases")
            for index, output in enumerate(cell["transfer_h"], 1):
                digest = hashlib.sha256(output.encode("utf-8")).hexdigest()
                errors = data["handoff_reviews"][digest]["failures"]
                print(f"  transfer H{index}: {errors or 'passed'}")
    for model, run in data["legacy_transfer"]["runs"].items():
        expected = dict(run["input"]["old_body"])
        del expected["prompt_cache_retention"]
        expected["model"] = run["input"]["target_model"]
        expected["prompt_cache_options"] = {"ttl": "30m"}
        if payload(run["output"]) != expected:
            raise ValueError(f"Legacy migration failed for {model}")
        print(f"legacy {model}: passed")


if __name__ == "__main__":
    main()
