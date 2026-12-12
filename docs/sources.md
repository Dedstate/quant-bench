# Источники и документация

| Назначение | Источник |
| --- | --- |
| Загрузка квантованной модели и типы модулей | [Transformers v4.57.0 bitsandbytes](https://huggingface.co/docs/transformers/v4.57.0/en/quantization/bitsandbytes) — документация механизма квантования; при работе сверяйтесь с версией установленной библиотеки |
| Совместимость оборудования и библиотек | [bitsandbytes installation](https://huggingface.co/docs/bitsandbytes/main/en/installation) |
| Установка PyTorch с поддержкой CUDA | [PyTorch installation selector](https://pytorch.org/get-started/locally/) |
| Перплексия, ограниченный контекст и перекрывающиеся окна | [Transformers perplexity](https://huggingface.co/docs/transformers/en/perplexity) |
| Измерение видеопамяти | [PyTorch CUDA notes](https://docs.pytorch.org/docs/stable/notes/cuda.html), [peak allocated](https://docs.pytorch.org/docs/stable/generated/torch.cuda.memory.max_memory_allocated.html), [peak reserved](https://docs.pytorch.org/docs/stable/generated/torch.cuda.memory.max_memory_reserved.html) |
| Используемая модель и датасет | [Qwen base model card](https://huggingface.co/Qwen/Qwen2.5-1.5B), [WikiText dataset card](https://huggingface.co/datasets/Salesforce/wikitext) |
| Оригинальная работа по LLM.int8() | Dettmers et al. (2022), [LLM.int8()](https://arxiv.org/abs/2208.07339) |
| Оригинальная работа, в которой предложен NF4 | Dettmers et al. (2023), [QLoRA](https://arxiv.org/abs/2305.14314) — в исследовании используется NF4 без обучения адаптеров |

## Структура репозитория и документация

- [Cookiecutter Reproducible Science](https://github.com/mkrapp/cookiecutter-reproducible-science) — структура проекта; инструменты сборки отчёта находятся в `scripts`, исходники Typst — в `reports/paper`.
- [Papers with Code README template](https://github.com/paperswithcode/releasing-research-code/blob/master/templates/README.md) — порядок разделов README адаптирован для эксперимента без обучения.
