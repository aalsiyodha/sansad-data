"""Generate compact, reproducible agent documentation; no bulk data."""
import pathlib
try:
    from .common import atomic_text
except ImportError:
    from common import atomic_text
ROOT=pathlib.Path(__file__).resolve().parents[1]
SOURCES=("llm/llms.txt","llm/AGENTS.md","docs/integration.md","docs/data-dictionary.md","docs/data-model.md","docs/status.md","docs/legislative-versions.md","docs/pincode.md","docs/portraits.md","docs/party-sources.md","CITATION.md","LICENSE-DATA.md")
def render(root=ROOT):
    return "# Sansad Data — compact integration documentation\n\nGenerated from repository documentation; no live data claims. Read the catalogue and quality files at your chosen revision.\n\n"+"\n\n".join("## File: "+p+"\n\n"+(root/p).read_text(encoding="utf-8").strip() for p in SOURCES)+"\n"
if __name__=="__main__": atomic_text(ROOT/"llm/llms-full.txt",render())
