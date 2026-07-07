import argparse
import sys

from . import __version__
from .parser import read_spec
from .config import GATE_CONFIG
from .gates import scope, clarity, completeness, validation
from .report import format_report
from .core.failure_analyzer import FailureAnalyzer


def main():
    parser = argparse.ArgumentParser(
        prog="colony",
        description="Colony verification engine — structured gates for AI-generated code",
    )
    parser.add_argument("spec", help="Path to specification markdown file")
    parser.add_argument("--code", "-c", help="Path to code file (reads from stdin if omitted)")
    parser.add_argument("--version", "-v", action="version", version=f"colony {__version__}")
    args = parser.parse_args()

    spec = read_spec(args.spec)

    if args.code:
        with open(args.code) as f:
            code = f.read()
        code_path = args.code
    else:
        code = sys.stdin.read()
        code_path = "<stdin>"

    results = {}

    results["scope"] = scope.run(spec, code, GATE_CONFIG)
    results["clarity"] = clarity.run(spec, code, GATE_CONFIG)
    results["completeness"] = completeness.run(spec, code, GATE_CONFIG)
    results["validation"] = validation.run(spec, code, GATE_CONFIG)

    failures = [r for r in results.values() if r.get("status") == "FAIL"]
    if failures:
        analyzer = FailureAnalyzer()
        diagnoses = analyzer.analyze(failures)
        for d in diagnoses:
            results.setdefault("diagnoses", []).append(d)

    report = format_report(results, args.spec, code_path)
    print(report)

    final_status = "FAIL" if any(r.get("status") == "FAIL" for r in results.values()) else \
                   "WARN" if any(r.get("status") == "WARN" for r in results.values()) else "PASS"

    sys.exit(1 if final_status == "FAIL" else 0)


if __name__ == "__main__":
    main()
