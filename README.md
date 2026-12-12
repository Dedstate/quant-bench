# Квантование Qwen2.5-1.5B

Сравнение FP16, LLM.int8() и NF4 на полном WikiText-2 test. [Состояние и блокеры](STATUS.md) · [методика и черновик отчёта](REPORT.md) · [критерии](GOALS.md) · [источники](docs/sources.md).

## Google Colab

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Dedstate/quant-bench/blob/efca31919631637f340d82033bac458bb3785367/quant-bench.ipynb)

1. Откройте блокнот по кнопке. Пока репозиторий приватный, разрешите Colab доступ к нему через GitHub или скачайте [quant-bench.ipynb](quant-bench.ipynb) и загрузите файл через **Файл → Загрузить блокнот**. Внутри есть исходники проекта, учитывайте это при передаче файла.
2. Выберите **Среда выполнения → Сменить среду выполнения → GPU** (T4 или новее), затем **Выполнить все / Run all**. Оставьте вкладку открытой. Нужны доступ к GitHub либо встроенная копия, доступ к PyPI, PyTorch, Hugging Face и достаточно места для среды и весов. Каждый запуск создаёт новый каталог. Для повторного запуска лучше выбрать свежую виртуальную машину.
3. Распакуйте скачанный ZIP. Если браузер заблокировал загрузку, скачайте файл из панели **Файлы** по пути в конце вывода. При `OK` в `status.txt` откройте `results/report.md` вместе с PNG. В `results/` также сохраняются все JSON и версии. При `FAILED` проверьте `error.txt`, `run.log` и частичные результаты. ZIP включает доступные на момент сбоя данные диагностики и тестов. При потере виртуальной машины или исчерпании диска экспорт не гарантирован.

Блокнот загружает код эксперимента из коммита `659d2d9f72cedda5036e4a5f7653cbdb0d3040dc` и сверяет HEAD. Если Git недоступен, извлекает встроенный git archive с проверкой SHA-256 и идентификатора коммита. Способ получения и SHA записываются в `source.txt`. Токен вводить не нужно.

Отдельная среда uv с Python 3.12 сохраняет пакеты ядра Colab. По версии CUDA, поддерживаемой драйвером, выбирается PyTorch 2.8.0 cu126 или cu128 (для Blackwell нужен cu128). После preflight и тестов запускается `bench.py`, который сам вызывает `report.py`. Первый реальный запуск на GPU ещё предстоит.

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
