"""Verify the frozen evidence and current publication without rewriting outputs."""

import json

import pymupdf as pdf

from build import PAPER, REPORTS, artifacts, require, sha, validate, windows


def inspect_pdf(path):
    fonts = set()
    pages = []
    with pdf.open(path) as doc:
        require(len(doc) > 0, f"Empty PDF: {path}")
        for page in doc:
            require(page.get_pixmap().width > 0, "Render failure")
            fonts.update(font[0] for font in page.get_fonts())
            for link in page.get_links():
                require(
                    link.get("uri") or 0 <= link.get("page", -1) < len(doc),
                    "Link target",
                )
            text = page.get_text()
            require("�" not in text, "Invalid text encoding")
            pages.append(text)
        require(
            fonts and all(doc.extract_font(i)[3] for i in fonts),
            "Missing embedded font",
        )
    return "".join("".join(pages).split())


def contains(text, *values):
    for value in values:
        require("".join(str(value).split()) in text, f"Missing value: {value}")


def check():
    expected = validate()
    require(
        json.loads((PAPER / "metrics.json").read_text()) == expected,
        "Stale publication data",
    )
    for path, output in artifacts():
        require(path.read_bytes() == output, f"Stale artifact: {path}")

    paper = inspect_pdf(REPORTS / "QuantBench.pdf")
    chart = inspect_pdf(REPORTS / "figures/quantbench.pdf")
    common = expected["common"]
    n = common["tokens"]
    intervals = list(windows(n))
    start, first, end = intervals[-1]
    contains(
        paper,
        n,
        n - 1,
        len(intervals),
        len(intervals) - 2,
        end - first,
        end - start,
        common["python"],
        common["driver"],
        expected["facts"]["revision"],
        *(common[k] for k in ("model_sha", "data_sha", "token_sha256", "code")),
    )
    for row in expected["rows"]:
        contains(paper, row["mode"], *row["memory"], *row["quality"])
        contains(
            chart, row["mode"], round(row["load"]), round(row["peak"]), row["signed"]
        )
    refs = json.loads((PAPER / "references.json").read_text())
    with pdf.open(REPORTS / "QuantBench.pdf") as doc:
        urls = {link.get("uri") for page in doc for link in page.get_links()}
    for ref in refs:
        for item in ref:
            if "url" in item:
                require(item["url"] in urls, item["url"])
    print(
        f"Verified {n - 1} targets per mode, archive, tables, figure, references and rebuild"
    )
    print(sha(REPORTS / "QuantBench.pdf"), "QuantBench.pdf")


if __name__ == "__main__":
    check()
