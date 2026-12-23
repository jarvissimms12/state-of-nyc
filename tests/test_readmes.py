"""The READMEs must quote the same numbers as the committed results."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.sync_readmes import MARKER, READMES, live_values, render  # noqa: E402


@pytest.mark.parametrize("path", READMES, ids=lambda p: p.parent.name)
def test_readme_live_numbers_match_results(path):
    text = path.read_text(encoding="utf-8")
    assert MARKER.search(text), "no live markers found"
    assert text.count("<!--live:") == text.count("<!--/live-->") == len(MARKER.findall(text))
    assert render(text, live_values()) == text, "stale: run python tools/sync_readmes.py"


def test_render_replaces_values_and_rejects_unknown_names():
    assert render("a <!--live:x-->1<!--/live--> b", {"x": "2"}) == "a <!--live:x-->2<!--/live--> b"
    with pytest.raises(KeyError):
        render("<!--live:nope-->1<!--/live-->", {"x": "2"})
