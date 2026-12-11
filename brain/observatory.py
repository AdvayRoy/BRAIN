"""Render an offline replay from an explicit checkout or synthetic experiment. No remote assets or runtime server."""

import json
from pathlib import Path


def page_html(report):
    if report.get("synthetic") is not True and report.get("checkout") is not True:
        raise ValueError("expected a synthetic experiment or a local checkout trace")
    base = Path(__file__).parent
    if report.get("checkout"):
        import base64

        template = (base / "desk.html").read_text()
        for ext in ("css", "js"):
            template = template.replace("__" + ext.upper() + "__", (base / ("desk." + ext)).read_text())
        template = template.replace("__MARK__", (base / "mark.svg").read_text())
        template = template.replace(
            "__FONT__", base64.b64encode((base / "inter.woff2").read_bytes()).decode()
        )
        template = template.replace("__CONNECT__", "'self'" if report.get("live") else "'none'")
    else:
        template = (base / "observatory.html").read_text()
    payload = json.dumps(report, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    html = template.replace("__EXPERIMENT_DATA__", payload.replace("<", "\\u003c"))
    return html


def render(report, destination: Path):
    html = page_html(report)
    with destination.open("x", encoding="utf-8") as output:
        output.write(html)
