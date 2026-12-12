# Квантование Qwen2.5-1.5B

Сравнение FP16, LLM.int8() и NF4 на полном WikiText-2 test. [Состояние и блокеры](STATUS.md) · [методика и черновик отчёта](REPORT.md) · [критерии](GOALS.md) · [источники](docs/sources.md).

## Один запуск на GPU

Из корня этой версии репозитория в Bash на Linux x86_64 с Python 3.12, одной свободной NVIDIA T4 или новее, драйвером с поддержкой CUDA 12.6 и доступом к PyPI, download.pytorch.org и Hugging Face (включая загрузку файлов). Пример для новой виртуальной среды. Веса и корпус сохраняются в стандартном пользовательском кэше Hugging Face. Публичные ресурсы не требуют токена.

```bash
set -e
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r requirements-experiment.in
python -m pip check
export CUDA_VISIBLE_DEVICES=0
python scripts/preflight.py --require-cuda
python -m unittest discover -s tests -v
python bench.py results/run01
```

Укажите новый каталог. Процесс фиксирует SHA модели (общий с токенизатором) и данных один раз. Сначала каждый режим проходит smoke на первых 768 токенах, затем полный тест. Каждый запуск получает отдельный процесс. При ошибке серия останавливается. Проверьте traceback и status в JSON соответствующего запуска, устраните причину и повторите серию в новом каталоге без выгрузки на CPU. При нехватке памяти используйте более вместительную GPU для всех режимов. Успех preflight сам по себе не проверяет ядра bitsandbytes.

Сохраните каталог целиком. В нём manifest.json и packages.txt, smoke-*.json и full-*.json с байтами, NLL, количеством целей, SHA-256 JSON-списка токенов и параметрами среды, report.md с таблицей, memory.png и ppl.png. Проверьте в полных JSON совпадение common, 196 проекций в каждом квантованном режиме (28 слоёв × 7), отсутствие ошибок. Перед сдачей проверьте интерпретацию и требования курса.

Повторная сборка отчёта по трём полным записям и отдельный повтор эксперимента на закреплённых ревизиях в той же среде:

```bash
python report.py results/run01
python bench.py results/run02 --replay results/run01/manifest.json
```

Для восстановления GPU-пакетов в чистой среде на том же оборудовании используйте `python -m pip install --extra-index-url https://download.pytorch.org/whl/cu126 -r results/run01/packages.txt` и проверьте `python -m pip check`. Сохраните тот же исходный код и драйвер. Повторный запуск заново записывает фактическое окружение.

## Локальная проверка без GPU и без скачивания модели

В отдельной среде Python 3.12 на Linux x86_64:

```bash
python3.12 -m venv venv
source venv/bin/activate
python -m pip install --extra-index-url https://download.pytorch.org/whl/cpu -r evidence/cpu.txt
python -m pip check
python -m unittest discover -s tests -v
python scripts/preflight.py
```

Тесты проверяют перекрытие и хвосты окон, каузальный сдвиг на маленькой случайной Qwen2, сумму NLL против FP64, конфигурации, сравнимость и сборку отчёта во временном каталоге. Без зависимостей доступны базовые проверки Python 3.10+, часть тестов пропускается. Для маршрутов skills см. [AGENTS.md](AGENTS.md), для исходной проверки каркаса — [docs/verification.md](docs/verification.md).
