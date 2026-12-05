"""Build a clean snapshot without mutating the checkout.
The destination must not exist. No network or publication.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def build(destination):
    destination = Path(destination).resolve()
    if destination.exists() or destination == ROOT or ROOT.is_relative_to(destination):
        raise ValueError("destination must be new and must not contain source")
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Copy tracked inputs only; no .git, credentials, caches or local untracked data.
    with tempfile.TemporaryDirectory(prefix=".sansad-build-", dir=destination.parent) as stage:
        work = Path(stage) / "snapshot"
        work.mkdir()
        names = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).split(b"\0")
        for name in names:
            if not name:
                continue
            rel = Path(os.fsdecode(name))
            src = ROOT / rel
            if src.is_symlink() or not src.is_file():
                raise ValueError(f"missing or unsupported tracked input: {rel}")
            target = work / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
        for args in (["collectors/build_all.py"], ["-m", "collectors.build_profile_view"], ["-m", "collectors.build_identity_review_queue"], ["-m", "collectors.build_relational", "data", "data/experimental/relational"], ["-m", "collectors.coverage_report"], ["-m", "collectors.build_fact_view"], ["-m", "collectors.source_policy"], ["-m", "collectors.build_career_view"]):
            subprocess.run([sys.executable, *args], cwd=work, check=True)
        if destination.exists():
            raise ValueError("destination appeared during build")
        work.rename(destination)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("destination", type=Path)
    build(p.parse_args().destination)

if __name__ == "__main__":
    main()
