"""Run the documented commands and preserve real exits, logs, and provenance."""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    out = args.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    commands = [
        ("retrieve", [sys.executable, "fetch_inputs.py"]),
        ("tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]),
        ("analyze", [sys.executable, "analyze.py", "--output-dir", str(out / "analysis"),
                     "--operator", "GitHub Actions automated check" if os.environ.get("GITHUB_ACTIONS") else "Automated check"])]
    record = {"started_at_utc": datetime.now(timezone.utc).isoformat(),
              "platform": platform.platform(), "python": sys.version,
              "execution": "automated, not a personal manual run",
              "github_run_id": os.environ.get("GITHUB_RUN_ID"),
              "github_commit": os.environ.get("GITHUB_SHA"),
              "runner_os": os.environ.get("RUNNER_OS"),
              "commands": [], "complete": False}
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    status = 0
    for name, command in commands:
        result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8")
        (out / (name + ".stdout.log")).write_bytes(result.stdout.encode("utf-8"))
        (out / (name + ".stderr.log")).write_bytes(result.stderr.encode("utf-8"))
        print(f"=== {name}: exit {result.returncode} ===", flush=True)
        print(result.stdout, end="")
        print(result.stderr, end="", file=sys.stderr)
        record["commands"].append({"stage": name, "argv": command, "exit_code": result.returncode})
        if result.returncode:
            status = result.returncode
            break
    record["complete"] = status == 0
    record["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    record["code_sha256"] = {
        p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(ROOT.rglob("*.py"))}
    (out / "EXECUTION.json").write_bytes((json.dumps(record, indent=2) + "\n").encode("utf-8"))
    if status == 0 and os.environ.get("GITHUB_STEP_SUMMARY"):
        a = json.loads((out / "analysis/results.json").read_text(encoding="utf-8"))["analysis"]
        summary = [
            "# Public PBT data reanalysis", "",
            "AI-assisted code; automated CI execution. Original mutation experiments were not rerun.", "",
            "| Input budget | Count / denominator | Percent | Paper match |",
            "| ---: | ---: | ---: | :---: |"]
        for p in a["curve"]:
            if "matches_paper" in p:
                summary.append(f"| {p['input_limit']} | {p['mutations_found']}/{p['denominator']} | {p['percent']:.5f}% | {p['matches_paper']} |")
        summary += ["", f"20-input pooled: {a['pooled_fraction_20']['percent']:.8f}%.",
                    f"Equal-project mean ({a['eligible_project_count']} eligible projects): {a['equal_project_mean_fraction_20']['percent']:.8f}%.",
                    "", "The omission range is descriptive, not a confidence interval. See the report and downloadable evidence bundle."]
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
            stream.write("\n".join(summary) + "\n")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
