# ИИ в ПромТехе

Практические работы по разработке приложений с языковыми моделями. Python 3.11.

**Финальный проект — [Помощник мастера смены](module_08/)**  
[Пояснительная записка](module_08/REPORT.md) · [Пример заявки](module_08/examples/A/shift.md) · [Пример отказа](module_08/examples/G/shift.md)

## Практические работы

| Модуль | Работа | Отчёт | Результаты |
|:---:|---|---|---|
| 00 | [Первые вызовы GigaChat и Hugging Face](module_00/) | [Открыть](module_00/REFLECTION.md) | [Запуски](module_00/evidence/) |
| 01 | [Параметры модели и резервный API](module_01/) | [Открыть](REFLECTION.md) | [Запуски](module_01/evidence/) |
| 02 | [Промпты и разбор заявок](module_02/) | [Открыть](module_02/REPORT.md) | [Запуски](module_02/evidence/) |
| 03 | [Семантический поиск в Qdrant](module_03/) | [Открыть](module_03/REPORT.md) | [Запуски](module_03/evidence/) |
| 04 | [Ответы с опорой на документы](module_04/) | [Открыть](module_04/REPORT.md) | [Запуски](module_04/evidence/) |
| 05 | [Цепочки LangChain](module_05/) | [Открыть](module_05/REPORT.md) | [Запуски](module_05/evidence/) |
| 06 | [Сервер и клиент MCP](module_06/) | [Открыть](module_06/REPORT.md) | [Запуски](module_06/evidence/) |
| 07 | [Агент с подтверждением действий](module_07/) | [Открыть](module_07/RESULTS.md) | [Запуски](module_07/evidence/) |
| 08 | [Помощник мастера смены](module_08/) | [Открыть](module_08/REPORT.md) | [Запуски](module_08/examples/) |

## Быстрый запуск проекта

Откройте PowerShell в корне репозитория. Для автономной демонстрации ключи не нужны.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r module_08/requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s module_08 -v
.\.venv\Scripts\python.exe module_08/shift.py --offline "КМ-101 шумит. Проверь журнал и статус, заведи заявку на осмотр."
```

Введите «ДА», чтобы сохранить заявку в учебной базе. Любой другой ответ отменяет запись. Результаты появятся в `module_08/outbox/`. В автономном режиме порядок шагов задан заранее. Для выбора действий через GigaChat настройте ключи и уберите `--offline`.

## Настройка всех модулей

В созданном окружении выполните команды из корня репозитория.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Заполните `GIGACHAT_CREDENTIALS` и `HF_API_KEY` в локальном файле `.env`. Для проверки обоих провайдеров и запуска экспериментов модуля 01 выполните следующие команды.

```powershell
.\.venv\Scripts\python.exe module_00/hello_llm.py
.\.venv\Scripts\python.exe module_01/llm_client.py
.\.venv\Scripts\python.exe module_01/streaming_chat.py
.\.venv\Scripts\python.exe module_01/token_tracker.py
```

## Возможные проблемы

| Симптом | Что проверить |
|---|---|
| Клиент не видит ключ | Проверьте имя переменной в корневом `.env` и наличие локального `.env` в папке модуля. |
| Ошибка TLS | Проверьте доверенные сертификаты и настройку `GIGACHAT_CA_BUNDLE_FILE` для клиента модуля 01. |
| Hugging Face возвращает HTTP 402 | Проверьте баланс Inference Providers. В модулях 00 и 01 сохранены фактические ответы об ошибке. |
