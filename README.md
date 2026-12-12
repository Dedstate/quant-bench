# QuantBench · Квантование Qwen2.5-1.5B

Какую долю памяти экономят LLM.int8() и NF4 при инференсе и как при этом меняется предсказание следующего токена? Мы сравнили три представления одной базовой модели без дообучения на NVIDIA Tesla T4.

[Читать исследование (PDF)](reports/QuantBench.pdf) · [Рукопись](reports/paper/manuscript.typ) · [Измерения и журналы](data/raw/colab-iqkkvjv3) · [Сборка и редактирование](reports/BUILD.md)

**Статус** — версия для авторского утверждения текста и оформления. Финальный релиз не опубликован.

![Память после загрузки и на пике, относительный рост перплексии и связь пика с перплексией](reports/figures/quantbench.png)

[Векторный рисунок](reports/figures/quantbench.svg) · [PDF рисунка](reports/figures/quantbench.pdf)

## Requirements

Для сборки публикации на CPU нужны Python 3.12 и две закреплённые зависимости. В Linux x86-64 с uv выполните из корня репозитория

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements/publication.txt
```

## Training

Обучение и дообучение не проводились. Представление весов менялось при загрузке модели.

## Evaluation

### Воспроизведение публикации без GPU

```sh
.venv/bin/python scripts/build.py
.venv/bin/python scripts/check.py
```

Сборка не скачивает модель. Она сверяет [архив Colab](data/raw/colab-iqkkvjv3/quant-bench-iqkkvjv3-results.zip) и распакованные файлы, затем пересчитывает таблицы и рисунок по трём полным проходам. Короткие запуски служат для диагностики. [Отчёт запуска](data/raw/colab-iqkkvjv3/results/report.md) сохранён как часть эксперимента.

Для полного набора CPU-тестов в той же среде дополнительно выполните

```sh
uv pip install --python .venv/bin/python --no-deps torch==2.8.0+cpu --index-url https://download.pytorch.org/whl/cpu
uv pip install --python .venv/bin/python -r requirements/tests.txt -r requirements/experiment.in
uv pip check --python .venv/bin/python
.venv/bin/python -m unittest discover -s tests -v
```

### Повтор измерений на GPU

[Инструкция для GPU](docs/experiment.md) · [Блокнот Colab](notebooks/quant-bench.ipynb) · [Манифест серии](data/raw/colab-iqkkvjv3/results/manifest.json) · [Источники](docs/sources.md)

[bench.py](src/bench.py) проводит измерения. [report.py](src/report.py) проверяет сопоставимость проходов и создаёт отчёт запуска. Для повторов используйте отдельный каталог. Блокнот закрепляет [исходную ревизию эксперимента](https://github.com/Dedstate/quant-bench/commit/4188499d0db1eaf42d6ff6ea4af8356ab00abd63).

Для повтора используйте отдельное окружение GPU из инструкции выше. Команда для закреплённых ревизий модели и корпуса

```sh
python src/bench.py data/runs/replay01 --replay data/raw/colab-iqkkvjv3/results/manifest.json
```

## Pre-trained Models

[Qwen/Qwen2.5-1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B/tree/8faed761d45a263340a0528343f099c05c9a4323) — базовая модель и токенизатор для всех режимов. При повторе измерений код загружает их и [WikiText](https://huggingface.co/datasets/Salesforce/wikitext/tree/b08601e04326c79dfdd32d625aee71d232d685c3) из Hugging Face.

## Results

### WikiText-2 test · NVIDIA Tesla T4

На полном тестовом разделе WikiText-2 каждый режим предсказал 299 077 токенов. Переход от INT8 к NF4 сэкономил ещё 554,09 МиБ на пике при росте перплексии на 6,19 % относительно INT8.

| Режим | После загрузки, МиБ | Пик, МиБ | Экономия на пике | PPL ↓ | Изменение PPL |
| --- | ---: | ---: | ---: | ---: | ---: |
| FP16 | 2 944,40 | 3 693,25 | — | 9,8550 | — |
| INT8 | 1 712,61 | 2 462,52 | 33,32 % | 9,9185 | +0,64 % |
| NF4 | 1 159,59 | 1 908,44 | 48,33 % | 10,5320 | +6,87 % |

В таблице база сравнения — FP16. Измерена память тензоров PyTorch. Резерв аллокатора и прочие расходы GPU в неё не входят. Меньшая PPL означает более точное предсказание на этом корпусе. Выводы ограничены моделью, токенизацией и протоколом данной серии.

## Contributing

Правьте [рукопись](reports/paper/manuscript.typ) и оформление в `reports/paper/`. После изменений [пересоберите публикацию](reports/BUILD.md) и приложите обновлённые PDF и рисунки. [Проверка GitHub Actions](.github/workflows/publication.yml) повторяет сборку на CPU. Исходную серию в `data/raw/` сохраняйте неизменной.

## License

Собственный программный код QuantBench распространяется по [лицензии MIT](LICENSE). Лицензия MIT не распространяется на текст исследования, опубликованные отчёты, рисунки, экспериментальные данные, модели, датасеты и сторонние материалы. Сторонние компоненты сохраняют исходные лицензии.

[Шрифты и лицензии OFL](reports/paper/fonts) · [Лицензии сторонних материалов](docs/third-party).
