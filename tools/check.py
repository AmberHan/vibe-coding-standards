"""Run the same offline checks locally and in CI."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", help="check each commit after this SHA (default HEAD only)")
    parser.add_argument("--branch-base", help="new branch comparison ref")
    parser.add_argument("--maintenance", action="store_true")
    args = parser.parse_args()
    scan = [sys.executable, "tools/check_commits.py"]
    history = scan.copy()
    if args.since is not None:
        history.extend(["--since", args.since])
    if args.branch_base:
        history.extend(["--branch-base", args.branch_base])
    if args.maintenance:
        history.append("--maintenance")
    bash = os.environ.get("VERIFY_BASH", "bash")
    if os.name == "nt" and "VERIFY_BASH" not in os.environ:
        candidate = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"
        if candidate.exists():
            bash = str(candidate)
    env = {**os.environ, "VERIFY_BASH": bash, "PYTHONUTF8": "1"}
    commands = [
        history,
        [*scan, "--all"],
        [sys.executable, "tools/check_docs.py"],
        [sys.executable, "tools/check_ownership.py", "examples/ownership.json"],
        [bash, "-n", "templates/verify.sh"],
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        ["git", "diff", "--check"],
        ["git", "diff", "--cached", "--check"],
    ]
    for command in commands:
        print("+", *command, flush=True)
        try:
            result = subprocess.run(command, cwd=ROOT, env=env)
        except OSError as error:
            parser.exit(1, f"{error}\n")
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
