"""Render an offline replay from the synthetic experiment. No remote assets or runtime server."""

import json
from pathlib import Path


def render(report, destination: Path):
    if report.get("synthetic") is not True:
        raise ValueError("the demonstration export requires synthetic inputs")
    template = Path(__file__).with_name("observatory.html").read_text()
    payload = json.dumps(report, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    html = template.replace("__EXPERIMENT_DATA__", payload.replace("<", "\\u003c"))
    with destination.open("x", encoding="utf-8") as output:
        output.write(html)
