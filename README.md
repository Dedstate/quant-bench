# QuantBench

A reproducible study of the memory–quality trade-off in weight quantization for Qwen2.5-1.5B. We compare FP16, LLM.int8(), and NF4 on a single NVIDIA Tesla T4, without training or fine-tuning.

[Read the paper (Russian, PDF)](reports/QuantBench.pdf) · [Manuscript](reports/paper/manuscript.typ) · [Raw results](data/raw/colab-iqkkvjv3) · [Russian README](README.ru.md)

![GPU memory after loading and at peak, perplexity changes, and the memory–perplexity trade-off](reports/figures/quantbench.png)

[SVG figure](reports/figures/quantbench.svg) · [PDF figure](reports/figures/quantbench.pdf)

## Results

All three configurations evaluate 299,077 target tokens from the complete WikiText-2 test split.

| Precision | Memory after loading (MiB) | Peak (MiB) | Peak memory saved | Perplexity ↓ | Change in perplexity |
| --- | ---: | ---: | ---: | ---: | ---: |
| FP16 | 2,944.40 | 3,693.25 | — | 9.8550 | — |
| INT8 | 1,712.61 | 2,462.52 | 33.32% | 9.9185 | +0.64% |
| NF4 | 1,159.59 | 1,908.44 | 48.33% | 10.5320 | +6.87% |

Relative changes use FP16 as the baseline. Moving from INT8 to NF4 saved a further 554.09 MiB at peak, with a 6.19% increase in perplexity relative to INT8.

Memory refers to GPU memory allocated to PyTorch tensors, not total device memory or unused reserved memory. Lower perplexity indicates a higher geometric mean probability assigned to the correct tokens. The results apply to the model, dataset, and experimental conditions used here; they are not a general claim about quantization quality.

## Reproduce the report on CPU

The report can be rebuilt without downloading the model or using a GPU. On Linux x86-64, use Python 3.12 and [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements/publication.txt
.venv/bin/python scripts/build.py
.venv/bin/python scripts/check.py
```

The build checks the [original Colab archive](data/raw/colab-iqkkvjv3/quant-bench-iqkkvjv3-results.zip) against its extracted files and regenerates tables and figures from three complete runs. Short runs are preliminary checks.

To run the CPU test suite:

```sh
uv pip install --python .venv/bin/python --no-deps torch==2.8.0+cpu --index-url https://download.pytorch.org/whl/cpu
uv pip install --python .venv/bin/python -r requirements/tests.txt -r requirements/experiment.in
uv pip check --python .venv/bin/python
.venv/bin/python -m unittest discover -s tests -v
```

## Repeat the GPU experiment

[GPU setup](docs/experiment.md) · [Colab notebook](notebooks/quant-bench.ipynb) · [Experiment manifest](data/raw/colab-iqkkvjv3/results/manifest.json) · [Sources](docs/sources.md)

Set up a separate environment using the GPU guide. Replay the pinned experiment configuration:

```sh
python src/bench.py data/runs/replay01 --replay data/raw/colab-iqkkvjv3/results/manifest.json
```

[bench.py](src/bench.py) runs the measurements; [report.py](src/report.py) checks comparability and generates a report. The notebook uses the [original experiment code revision](https://github.com/Dedstate/quant-bench/commit/4188499d0db1eaf42d6ff6ea4af8356ab00abd63).

All configurations use the same [Qwen2.5-1.5B revision](https://huggingface.co/Qwen/Qwen2.5-1.5B/tree/8faed761d45a263340a0528343f099c05c9a4323), tokenizer, and [WikiText revision](https://huggingface.co/datasets/Salesforce/wikitext/tree/b08601e04326c79dfdd32d625aee71d232d685c3). INT8 and NF4 weight quantization take place at model load time.

## Repository

| Path | Contents |
| --- | --- |
| [src/](src/) | Benchmark and report generation |
| [data/raw/](data/raw/) | Original measurements and logs |
| [notebooks/](notebooks/) | Experiment notebook |
| [reports/](reports/) | Paper, typesetting source, and figures |
| [tests/](tests/) | Automated checks |

Keep the original results in `data/raw/` unchanged and write new runs to separate directories. To edit the paper or its layout, follow the [report build guide](reports/BUILD.md). The [publication workflow](.github/workflows/publication.yml) checks the CPU build.

## License

The code is available under the [MIT License](LICENSE). This license does not cover the research text, reports, figures, experimental data, models, datasets, or third-party material. Third-party components retain their original licenses.

[Font licenses](reports/paper/fonts) · [Third-party notices](docs/third-party)
