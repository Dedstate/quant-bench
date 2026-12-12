import json
import math
import sys
from pathlib import Path

from bench import MODES, PROTOCOL


def compare(records):
    if [r["mode"] for r in records] != list(MODES):
        raise ValueError("Expected FP16, INT8 and NF4")
    common = records[0]["common"]
    for key in (
        "model_sha",
        "data_sha",
        "token_sha256",
        "gpu",
        "uuid",
        "software",
        "driver",
        "cuda",
        "python",
        "code",
        "capacity",
        "platform",
        "capability",
    ):
        if not common.get(key):
            raise ValueError(key)
    if common["stage"] != "full" or any(common[k] != v for k, v in PROTOCOL.items()):
        raise ValueError("Unexpected protocol")
    rows = []
    for r in records:
        mode = r["mode"]
        if r["status"] != "ok" or r["common"] != common:
            raise ValueError("Failed or incompatible run")
        v = r["verified"]
        if (
            v["int8"] != (196 if mode == "INT8" else 0)
            or v["nf4"] != (196 if mode == "NF4" else 0)
            or (mode == "INT8" and v["threshold"] != 6)
            or (
                mode == "NF4"
                and (v["double_quant"] is not False or v["compute"] != "float16")
            )
            or not v["device_map"]
            or set(v["device_map"].values()) - {"0", "cuda:0"}
        ):
            raise ValueError("Invalid quantization")
        if not (
            0 < r["loaded"] <= r["peak"]
            and r["targets"] == common["tokens"] - 1 > 0
            and math.isfinite(r["nll"])
            and r["nll"] >= 0
        ):
            raise ValueError("Invalid metrics")
        ppl = math.exp(r["nll"] / r["targets"])
        if not math.isclose(ppl, r["ppl"]):
            raise ValueError("Inconsistent PPL")
        base = records[0]
        rows.append(
            (
                mode,
                r["loaded"] / 2**20,
                100 * (1 - r["loaded"] / base["loaded"]),
                r["peak"] / 2**20,
                100 * (1 - r["peak"] / base["peak"]),
                ppl,
                ppl - base["ppl"],
                100 * (ppl / base["ppl"] - 1),
            )
        )
    return rows


def generate(root):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    records = [json.loads((root / f"full-{mode}.json").read_text()) for mode in MODES]
    rows = compare(records)
    c = records[0]["common"]
    for name, metrics, unit in [
        ("memory", [(1, "После загрузки"), (3, "Пик")], "Выделено, МиБ"),
        ("ppl", [(5, "PPL")], "Перплексия"),
    ]:
        fig, ax = plt.subplots(layout="constrained")
        for i, (index, label) in enumerate(metrics):
            bars = ax.bar(
                [j + i * 0.38 for j in range(3)],
                [row[index] for row in rows],
                0.38,
                label=label,
            )
            ax.bar_label(bars, fmt="%.3f")
        ax.set_xticks([j + 0.19 * (len(metrics) - 1) for j in range(3)], MODES)
        ax.set_ylabel(unit)
        ax.set_title("Qwen2.5-1.5B · WikiText-2 · база FP16")
        ax.margins(y=0.18)
        ax.legend(loc="upper center", ncols=2)
        fig.savefig(root / f"{name}.png", dpi=160)
        plt.close(fig)
    section = f"""GPU {c["gpu"]} ({c["capacity"] / 2**30:.2f} ГиБ), драйвер {c["driver"]}, CUDA {c["cuda"]}, Python {c["python"]}.
Ревизия модели и токенизатора `{c["model_sha"]}`, корпуса `{c["data_sha"]}`. Целей {c["tokens"] - 1}.
Исходные записи [FP16](full-FP16.json), [INT8](full-INT8.json), [NF4](full-NF4.json), [версии](packages.txt).

|Режим|Загрузка, МиБ|Экономия, %|Пик, МиБ|Экономия, %|PPL|ΔPPL|ΔPPL, %|
|---|---:|---:|---:|---:|---:|---:|---:|
"""
    for mode, *values in rows:
        section += "|" + mode + "|" + "|".join(f"{x:.4f}" for x in values) + "|\n"
    section += "\n![Память](memory.png)\n\n![Перплексия](ppl.png)\n\n## Интерпретация и заключение\n\n"
    for mode, _, load, _, peak, _, delta, percent in rows[1:]:
        quality = "хуже" if delta > 0 else "лучше" if delta < 0 else "так же"
        section += f"{mode} относительно FP16 даёт экономию при загрузке {load:.3f} %, на пике {peak:.3f} %. Модель предсказывает текст {quality} (ΔPPL {percent:+.4f} %).\n\n"
    section += "Отрицательная экономия означает рост потребления. Различие между экономией при загрузке и на пике отражает вклад рабочей памяти при оценке. Статистическая значимость различий не проверялась.\n\n"
    template = Path(__file__).with_name("REPORT.md").read_text()
    header, methods, rest = template.split("<!-- pending -->")
    report = (
        header
        + methods.split("<!-- end -->")[1]
        + section
        + rest.split("<!-- end -->")[1]
    )
    (root / "report.md").write_text(report)


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
