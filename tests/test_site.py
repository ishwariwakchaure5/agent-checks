import json

from agentchecks import cli
from agentchecks.site import build, verdict


def test_two_wins_make_a_pre_filter():
    assert verdict(2) == "useful pre-filter"
    assert verdict(1) == "needs a judge"


def test_page_gets_the_results_baked_in(tmp_path):
    page = build(cli.CHECKS, cli.RESULTS, tmp_path / "index.html")
    html = page.read_text()
    assert "/*RESULTS*/null" not in html

    start = html.index("const DATA = ") + len("const DATA = ")
    data = json.loads(html[start : html.index(";\n", start)].replace("<\\/", "</"))
    assert data["systems"] == ["AG2", "ChatDev", "Magentic", "MetaGPT"]
    assert len(data["modes"]) == 10
    repetition = data["modes"][0]
    assert repetition["detector"] == "repetition"
    assert repetition["cells"]["Magentic"]["real"] is True
