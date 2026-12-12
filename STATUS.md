# Состояние на 12.12.2026

Полная серия [Colab iqkkvjv3](results/colab-iqkkvjv3) завершена на Tesla T4. Пользователь предоставил [исходный ZIP](results/colab-iqkkvjv3/quant-bench-iqkkvjv3-results.zip) и [вывод.txt](results/colab-iqkkvjv3/console.txt). Оба сохранены без изменения содержимого, контрольные суммы записаны в [SHA256SUMS](results/colab-iqkkvjv3/SHA256SUMS). Рядом распакован весь архив, включая [run.log](results/colab-iqkkvjv3/run.log).

- [Код](results/colab-iqkkvjv3/source.txt) 4188499, [манифест](results/colab-iqkkvjv3/results/manifest.json), [16 тестов](results/colab-iqkkvjv3/tests.txt). Все три smoke и три full завершились успешно. Проверены хеш кода, версии пакетов, общие параметры внутри каждой серии, число целей и PPL из суммы NLL. Все полные записи прошли проверку report.compare. Повторная сборка во временной копии дала побайтно идентичные Markdown и PNG.
- [Отчёт с таблицей и графиками](results/colab-iqkkvjv3/results/report.md) основан только на full. В этой серии INT8 снизил пик выделенной памяти на 33,32 % при росте PPL на 0,64 %. NF4 снизил пик на 48,33 % при росте PPL на 6,87 %. Сравнение ограничено этой моделью, корпусом и протоколом.
- В первом запуске wsqhn1_4 на версии 659d2d9 прогрев FP16 завершился ошибкой. В [новой диагностике](results/colab-iqkkvjv3/results/smoke-FP16.json) на том же окне SDPA дал конечный результат, а отдельный eager_probe воспроизвёл NaN при 511 целях из 511. Первый замеченный неконечный выход при повторе — model.layers.0.self_attn.o_proj. Это не устанавливает точную операцию возникновения NaN. Диагностический повтор выполнен после измерения пика и исключён из сравнения.
- Для повторного запуска см. [README](README.md#google-colab). Для пересборки отчёта запустите python report.py на копии каталога results/colab-iqkkvjv3/results. Формат сдачи и принятие отчёта преподавателем не подтверждены.

## Publication preparation

- The [Publication Design Specification](docs/publication-design.md) is now recorded in the repository and routed from AGENTS.md. It defines the requested Typst layout, typography, figure/table design and visual acceptance checks. This is a specification only: the final Russian manuscript, Typst implementation and rendered PDF have not been completed or visually verified by this change.
