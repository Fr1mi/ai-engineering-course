# ai-engineering-course

## Модуль 01. Параметры модели

[Отчёт о шести экспериментах](REFLECTION.md) · [Клиент](module_01/llm_client.py) · [Вывод программ и скриншоты](module_01/evidence/)

Один вопрос о сменном журнале задан с разными настройками температуры, лимита токенов и роли. При ошибке GigaChat клиент передаёт исходный вопрос резервному провайдеру.

### Запуск в PowerShell

Из корня репозитория, Python 3.11.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item module_01/.env.example .env }
```

В корневом файле `.env` заполните `GIGACHAT_CREDENTIALS` и `HF_API_KEY`. Для второго ключа нужен доступ к Inference Providers. Файл с ключами исключён из Git.

```powershell
.\.venv\Scripts\python.exe module_01/llm_client.py
.\.venv\Scripts\python.exe module_01/streaming_chat.py
.\.venv\Scripts\python.exe module_01/token_tracker.py
```

Первая команда выводит ответ, задержку и расход токенов. Вторая показывает потоковый ответ. Третья читает локальную статистику клиента.

### Проверка резерва

Для воспроизведения сбоя перейдите в каталог модуля. Команда имитирует тайм-аут GigaChat только на время теста и делает реальный запрос к Hugging Face.

```powershell
Push-Location module_01
..\.venv\Scripts\python.exe -c "from unittest.mock import patch; import llm_client as c; patch.object(c, 'call_gigachat', side_effect=TimeoutError()).start(); c.main()"
Pop-Location
```

### Troubleshooting

| Симптом | Что проверить |
|---|---|
| Не найден GIGACHAT_CREDENTIALS | Убедиться, что .env лежит в корне и содержит ключ авторизации приложения |
| Ошибка TLS | Указать путь к доверенному сертификату в GIGACHAT_CA_BUNDLE_FILE |
| Истекло время ожидания GigaChat | Проверить соединение и адрес API в GIGACHAT_BASE_URL |
| HF_API_KEY не задан | Проверить имя переменной и доступ токена к Inference Providers |
| Hugging Face вернул HTTP 402 | Проверить доступный баланс для выбранной модели. В контрольном прогоне генерация была недоступна |
