# QuantBench · Квантование Qwen2.5-1.5B

Какую долю памяти экономят LLM.int8() и NF4 при инференсе и как при этом меняется предсказание следующего токена? Мы сравнили три представления одной базовой модели без дообучения на NVIDIA Tesla T4.

[Читать исследование (PDF)](publication/QuantBench.pdf) · [Рукопись](publication/manuscript.typ) · [Измерения и журналы](results/colab-iqkkvjv3) · [Сборка и редактирование](publication/BUILD.md)

**Статус** — версия для авторского утверждения текста и оформления. Финальный релиз не опубликован.

![Память после загрузки и на пике, относительный рост перплексии и связь пика с перплексией](publication/figures/quantbench.png)

[Векторный рисунок](publication/figures/quantbench.svg) · [PDF рисунка](publication/figures/quantbench.pdf)

## Результаты

На полном тестовом разделе WikiText-2 каждый режим предсказал 299 077 токенов. Переход от INT8 к NF4 сэкономил ещё 554,09 МиБ на пике при росте перплексии на 6,19 % относительно INT8.

| Режим | После загрузки, МиБ | Пик, МиБ | Экономия на пике | PPL ↓ | Изменение PPL |
| --- | ---: | ---: | ---: | ---: | ---: |
| FP16 | 2 944,40 | 3 693,25 | — | 9,8550 | — |
| INT8 | 1 712,61 | 2 462,52 | 33,32 % | 9,9185 | +0,64 % |
| NF4 | 1 159,59 | 1 908,44 | 48,33 % | 10,5320 | +6,87 % |

В таблице база сравнения — FP16. Измерена память тензоров PyTorch. Резерв аллокатора и прочие расходы GPU в неё не входят. Меньшая PPL означает более точное предсказание на этом корпусе. Выводы ограничены моделью, токенизацией и протоколом данной серии.

## Воспроизведение без GPU

Для Linux x86-64 с Python 3.12 и uv из корня репозитория выполните

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r publication/requirements.txt
.venv/bin/python publication/build.py
.venv/bin/python publication/check.py
```

Сборка не скачивает модель. Она сверяет [архив Colab](results/colab-iqkkvjv3/quant-bench-iqkkvjv3-results.zip) и распакованные файлы, затем пересчитывает таблицы и рисунок по трём полным проходам. Короткие запуски служат для диагностики. [Отчёт запуска](results/colab-iqkkvjv3/results/report.md) сохранён как часть эксперимента.

Для полного набора CPU-тестов в той же среде дополнительно выполните

```sh
uv pip install --python .venv/bin/python --no-deps torch==2.8.0+cpu --index-url https://download.pytorch.org/whl/cpu
uv pip install --python .venv/bin/python -r tests/requirements.txt -r requirements-experiment.in
uv pip check --python .venv/bin/python
.venv/bin/python -m unittest discover -s tests -v
```

## Повтор измерений

[Инструкция для GPU](docs/experiment.md) · [Блокнот Colab](quant-bench.ipynb) · [Манифест серии](results/colab-iqkkvjv3/results/manifest.json) · [Источники](docs/sources.md)

[bench.py](bench.py) проводит измерения. [report.py](report.py) проверяет сопоставимость проходов и создаёт отчёт запуска. Для повторов используйте отдельный каталог. Блокнот закрепляет [исходную ревизию эксперимента](https://github.com/Dedstate/quant-bench/commit/4188499d0db1eaf42d6ff6ea4af8356ab00abd63).

[Шрифты и лицензии OFL](publication/fonts) · [Условия сторонних материалов](docs/third-party). Лицензия на собственные материалы проекта не указана.
