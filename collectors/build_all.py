"""Offline compatibility pipeline. No acquisition or publication."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
STAGES = (
    ("normalize",),
    ("validate_release",),
    ("portrait_index",),
    ("membership_status",),
    ("build_biography_view",),
    ("export_standards", "--phase", "tables"),
    ("build_catalog",),
    ("export_standards", "--phase", "catalog"),
    ("validate_catalog",),
    ("build_agent_docs",),
    ("build_portal",),
)

def main():
    for name, *args in STAGES:
        subprocess.run([sys.executable, "-m", "collectors."+name, *args] if name in ("portrait_index","membership_status","build_biography_view") else [sys.executable, str(ROOT / "collectors" / (name + ".py")), *args],
                       cwd=ROOT, check=True)

if __name__ == "__main__":
    main()
