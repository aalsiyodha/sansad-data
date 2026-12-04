"""Offline validation and export; run from a disposable checkout."""
import pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
for name in ("normalize","validate_release","build_catalog","export_standards","build_catalog","export_standards","validate_catalog","build_agent_docs","build_portal"):
    subprocess.run([sys.executable,str(ROOT/"collectors"/(name+".py"))],cwd=ROOT,check=True)
