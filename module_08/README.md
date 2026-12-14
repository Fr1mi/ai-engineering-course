# Помощник мастера смены

Откройте PowerShell в папке с этим файлом. Нужен Python 3.11 с SQLite FTS5.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest test_shift -v
.\.venv\Scripts\python.exe shift.py --offline "КМ-101 шумит. Проверь журнал и статус, заведи заявку на осмотр."
```

Для записи в учебную базу введите **ДА**. Любой другой ответ отменяет запись. Результат в папке `outbox` с номером запроса. Сводка хранится в `shift.md`, последовательность действий в `trace.json`.

Для работы с GigaChat скопируйте .env.example в .env, если его ещё нет. Заполните GIGACHAT_CREDENTIALS локально и уберите флаг `--offline`. Задачи и извлечённые сведения поступают модели, поэтому используйте учебные данные. В автономном режиме выбор шага выполняется по заданному порядку.

[Записка и сценарии защиты](REPORT.md) · [Пример заявки](examples/A/shift.md) · [Пример отказа](examples/G/shift.md) · [Отмена оператором](examples/I/trace.json)
