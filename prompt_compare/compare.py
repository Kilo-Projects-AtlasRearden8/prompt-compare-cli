import datetime as dt
import difflib
import json
from pathlib import Path

from .client import EndpointResult, chat_completion

DEFAULT_RUN_DIR = Path("prompt_compare_runs")
DEFAULT_ENDPOINT = "http://localhost:11434"


def clip(text, width):
    text = str(text)
    if len(text) > width:
        return text[: width - 1].rstrip() + "\u2026"
    return text


def side_by_side(left_text, right_text, left_label="MODEL A", right_label="MODEL B", width=100):
    left_lines = left_text.splitlines() or [""]
    right_lines = right_text.splitlines() or [""]
    half = max(1, (width - 3) // 2)
    lines = []
    lines.append("{:<{w}} | {:<{w}}".format(left_label, right_label, w=half))
    lines.append("-" * width)
    matcher = difflib.SequenceMatcher(None, left_lines, right_lines, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for i in range(i1, i2):
                j = j1 + (i - i1)
                right = right_lines[j] if j1 <= j < j2 else ""
                lines.append(
                    "{:<{w}} | {}".format(clip(left_lines[i], half), right, w=half)
                )
        elif tag == "delete":
            for i in range(i1, i2):
                lines.append("{:<{w}} | ".format(clip(left_lines[i], half), w=half))
        elif tag == "insert":
            for j in range(j1, j2):
                lines.append("{:<{w}} | {}".format(" ", clip(right_lines[j], half), w=half))
        elif tag == "replace":
            count = max(i2 - i1, j2 - j1)
            for k in range(count):
                left = left_lines[i1 + k] if i1 + k < i2 else ""
                right = right_lines[j1 + k] if j1 + k < j2 else ""
                lines.append(
                    "{:<{w}} | {}".format(clip(left, half), right, w=half)
                )
    return "\n".join(lines)


def timestamp():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def save_run(run_dir, prompt, endpoint_a, model_a, result_a, endpoint_b, model_b, result_b, report):
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    stamp = timestamp()
    base = run_dir / ("run-" + stamp)
    data = {
        "prompt": prompt,
        "model_a": model_a,
        "endpoint_a": endpoint_a,
        "result_a": result_a.to_dict(),
        "model_b": model_b,
        "endpoint_b": endpoint_b,
        "result_b": result_b.to_dict(),
        "ran_at": stamp,
    }
    with open(base.with_suffix(".json"), "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
    with open(base.with_suffix(".md"), "w", encoding="utf-8") as handle:
        handle.write(report)
    return base.with_suffix(".json"), base.with_suffix(".md")


def build_report(prompt, endpoint_a, model_a, result_a, endpoint_b, model_b, result_a_text, result_b_text, diff_text, ran_at):
    lines = []
    lines.append("# Prompt Comparison")
    lines.append("")
    lines.append("**Prompt:**")
    lines.append("")
    lines.append(prompt)
    lines.append("")
    lines.append("**Model A:** {} @ {}".format(model_a, endpoint_a))
    lines.append("**Model B:** {} @ {}".format(model_b, endpoint_b))
    lines.append("**Ran at:** {}".format(ran_at))
    lines.append("")
    lines.append("## Model A")
    lines.append("")
    lines.append(result_a_text)
    lines.append("")
    lines.append("## Model B")
    lines.append("")
    lines.append(result_b_text)
    lines.append("")
    lines.append("## Side by Side")
    lines.append("")
    lines.append("```")
    lines.append(diff_text)
    lines.append("```")
    lines.append("")
    return "\n".join(lines)


def compare(prompt, endpoint_a=DEFAULT_ENDPOINT, model_a=None, endpoint_b=DEFAULT_ENDPOINT, model_b=None, run_dir=DEFAULT_RUN_DIR, timeout=60, width=100):
    if model_a is None or model_b is None:
        raise ValueError("both --model-a and --model-b are required")
    result_a = chat_completion(endpoint_a, model_a, prompt, timeout=timeout)
    result_b = chat_completion(endpoint_b, model_b, prompt, timeout=timeout)
    diff_text = side_by_side(
        result_a.content, result_b.content,
        left_label=model_a, right_label=model_b, width=width,
    )
    ran_at = timestamp()
    report = build_report(
        prompt, endpoint_a, model_a, result_a, endpoint_b, model_b,
        result_a.content, result_b.content, diff_text, ran_at,
    )
    json_path, md_path = save_run(
        run_dir, prompt, endpoint_a, model_a, result_a,
        endpoint_b, model_b, result_b, report,
    )
    return {
        "prompt": prompt,
        "model_a": model_a,
        "endpoint_a": endpoint_a,
        "result_a": result_a,
        "model_b": model_b,
        "endpoint_b": endpoint_b,
        "result_b": result_b,
        "diff": diff_text,
        "report": report,
        "json_path": json_path,
        "md_path": md_path,
        "ran_at": ran_at,
    }
