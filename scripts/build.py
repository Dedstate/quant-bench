"""Build with the project validator, without importing GPU libraries."""

import hashlib
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile
import typst

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
PAPER = REPORTS / "paper"
sys.path.insert(0, str(ROOT))
from src.report import compare, MODES
from src.bench import windows

run = ROOT / "data/raw/colab-iqkkvjv3/results"


def read(name):
    return json.loads((run / name).read_text())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fmt(x, digits=2, sign=False):
    return ("+" if sign and x > 0 else "") + f"{x:,.{digits}f}".replace(
        ",", " "
    ).replace(".", ",")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_archive():
    root = run.parent
    sums = root / "SHA256SUMS"
    require(
        sha(sums) == "d69a32c490175aac42137ad0e952e25e60c0d9a8afc2a174a85fa3497c98b18c",
        "Changed checksum list",
    )
    for line in sums.read_text().splitlines():
        digest, name = line.split()
        require(sha(root / name) == digest, name)
    with ZipFile(root / "quant-bench-iqkkvjv3-results.zip") as archive:
        for member in archive.infolist():
            if not member.is_dir():
                require(
                    (root / member.filename).read_bytes() == archive.read(member),
                    f"Archive mismatch: {member.filename}",
                )


def facts(metrics, raw, n):
    _, eight, four = metrics
    load_fp, load_int, load_nf = (r["load"] for r in metrics)
    peak_fp, peak_int, peak_nf = (r["peak"] for r in metrics)
    ppl_fp, ppl_int, ppl_nf = (r["ppl"] for r in metrics)
    loss_fp, loss_int, loss_nf = (r["nll"] / (n - 1) for r in raw)
    count = len(list(windows(n)))
    smoke = read("smoke-FP16.json")
    error = smoke["eager_probe"]["numerical_error"]
    require(
        error["nll"] == "nan" and "layers.0.self_attn.o_proj" in error["replay"],
        "Diagnostic",
    )
    require(
        peak_fp - peak_nf == load_fp - load_nf,
        "NF4 savings differ between load and peak",
    )
    return dict(
        revision=(run.parent / "source.txt").read_text().splitlines()[1],
        tokens=fmt(n, 0),
        targets=fmt(n - 1, 0),
        windows=fmt(count, 0),
        interior=fmt(count - 2, 0),
        warmup=fmt(smoke["warmup"]["nll"], 3),
        basePpl=fmt(ppl_fp, 4),
        intPpl=fmt(ppl_int, 4),
        nfPpl=fmt(ppl_nf, 4),
        baseLoad=fmt(load_fp),
        basePeak=fmt(peak_fp),
        overhead=fmt(peak_fp - load_fp, 0),
        intLoadSaving=eight["memory"][1],
        intPeakSaving=eight["memory"][3],
        nfLoadSaving=four["memory"][1],
        nfPeakSaving=four["memory"][3],
        intLoadDiff=fmt(load_fp - load_int),
        intPeakDiff=fmt(peak_fp - peak_int),
        nfPeakDiff=fmt(peak_fp - peak_nf),
        extraSaving=fmt(peak_int - peak_nf),
        extraPeakPercent=fmt(100 * (1 - peak_nf / peak_int)),
        savingGap=fmt(100 * (peak_nf / peak_fp - load_nf / load_fp)),
        peakShare=fmt(100 * (peak_fp - peak_int) / (peak_fp - peak_nf)),
        intPplDiff=fmt(ppl_int - ppl_fp, 4),
        extraPpl=fmt(ppl_nf - ppl_int, 4),
        intPplPercent=fmt(eight["delta"]),
        nfPplPercent=fmt(four["delta"]),
        extraPplPercent=fmt(100 * (ppl_nf / ppl_int - 1)),
        probabilityRatio=fmt(ppl_fp / ppl_nf, 4),
        intProbabilityDrop=fmt(100 * (1 - ppl_fp / ppl_int)),
        nfProbabilityDrop=fmt(100 * (1 - ppl_fp / ppl_nf)),
        intLossDiff=fmt(loss_int - loss_fp, 6),
        extraLoss=fmt(loss_nf - loss_int, 6),
        nfLossDiff=fmt(loss_nf - loss_fp, 6),
        lossShare=fmt(100 * (loss_int - loss_fp) / (loss_nf - loss_fp)),
    )


def validate():
    verify_archive()
    for line in (PAPER / "fonts/SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        require(sha(PAPER / "fonts" / name) == digest, name)
    raw = [read(f"full-{mode}.json") for mode in MODES]
    rows = compare(raw)
    common = raw[0]["common"]
    require(common["code"] == sha(ROOT / "src/bench.py"), "Code mismatch")
    require(read("manifest.json").items() <= common.items(), "Manifest mismatch")
    require(
        common["software"] == (run / "packages.txt").read_text().splitlines(),
        "Software mismatch",
    )
    n = common["tokens"]
    require(
        [j for _, f, t in windows(n) for j in range(f, t)] == list(range(1, n)),
        "Coverage",
    )
    metrics = []
    for r, (mode, load, saved, peak, ps, ppl, change, delta) in zip(raw, rows):
        require(math.isclose(math.exp(r["nll"] / (n - 1)), ppl), "PPL")
        metrics.append(
            dict(
                mode=mode,
                load=load,
                peak=peak,
                ppl=ppl,
                delta=delta,
                signed=fmt(delta, sign=True),
                memory=[fmt(x) for x in (load, saved, peak, ps, peak - load)],
                quality=[
                    fmt(r["nll"], 4),
                    fmt(r["nll"] / (n - 1), 6),
                    fmt(ppl, 4),
                    fmt(change, 4, True),
                    fmt(delta, 2, True),
                ],
            )
        )
    return dict(rows=metrics, common=common, facts=facts(metrics, raw, n))


def artifacts():
    for ext in ("pdf", "svg", "png"):
        yield (
            REPORTS / Path(f"figures/quantbench.{ext}"),
            compile_doc("artwork.typ", ext),
        )
    yield REPORTS / "QuantBench.pdf", compile_doc("main.typ", "pdf")


def compile_doc(src, fmt):
    output, warnings = typst.compile_with_warnings(
        str(PAPER / src),
        root=str(PAPER),
        format=fmt,
        font_paths=[str(PAPER / "fonts")],
        ignore_system_fonts=True,
        ppi=360,
    )
    if warnings:
        raise RuntimeError([str(w) for w in warnings])
    return output


if __name__ == "__main__":
    (PAPER / "metrics.json").write_text(
        json.dumps(validate(), ensure_ascii=False, indent=2) + "\n"
    )
    (REPORTS / "figures").mkdir(exist_ok=True)
    for target, output in list(artifacts()):
        target.write_bytes(output)
