import argparse
import sys

from .compare import DEFAULT_ENDPOINT, compare


def build_parser():
    parser = argparse.ArgumentParser(
        prog="prompt-compare",
        description="Run the same prompt against two OpenAI-compatible endpoints (default Ollama) and diff the outputs side by side.",
    )
    parser.add_argument("prompt", nargs="?", help="Prompt to send to both endpoints. Reads from stdin if omitted.")
    parser.add_argument("--endpoint-a", default=DEFAULT_ENDPOINT, help="First endpoint URL (default: %(default)s)")
    parser.add_argument("--endpoint-b", default=DEFAULT_ENDPOINT, help="Second endpoint URL (default: %(default)s)")
    parser.add_argument("--model-a", required=True, help="Model name for the first endpoint")
    parser.add_argument("--model-b", required=True, help="Model name for the second endpoint")
    parser.add_argument("--run-dir", default="prompt_compare_runs", help="Directory where run results are saved (default: prompt_compare_runs)")
    parser.add_argument("--timeout", type=int, default=60, help="Request timeout in seconds (default: 60)")
    parser.add_argument("--width", type=int, default=100, help="Side-by-side width in characters (default: 100)")
    return parser


def read_prompt(prompt_arg):
    if prompt_arg is not None:
        return prompt_arg
    return sys.stdin.read()


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    prompt = read_prompt(args.prompt)
    if not prompt.strip():
        parser.error("prompt is empty")
    try:
        result = compare(
            prompt=prompt,
            endpoint_a=args.endpoint_a,
            model_a=args.model_a,
            endpoint_b=args.endpoint_b,
            model_b=args.model_b,
            run_dir=args.run_dir,
            timeout=args.timeout,
            width=args.width,
        )
    except ValueError as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 2
    except Exception as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 1
    print(result["diff"])
    print("")
    print("saved: {}".format(result["json_path"]))
    print("saved: {}".format(result["md_path"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
