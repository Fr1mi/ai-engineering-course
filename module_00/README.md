# Первый запрос к LLM

Из каталога module_00 в окружении Python 3.11 выполните `python -m pip install -r requirements.txt`.
Скопируйте .env.example в .env, укажите ключ авторизации GigaChat и токен Hugging Face с доступом к Inference Providers. При необходимости выберите доступную чат-модель в HF_MODEL.

Запустите `python hello_llm.py`. Для каждого провайдера скрипт печатает ответ, сумму входных и выходных токенов и время запроса. Код выхода 1 означает, что хотя бы один ответ получить не удалось.

Для отдельной проверки GigaChat выполните `python hello_llm.py --giga-only`. Для сравнения провайдеров запустите скрипт без флага.

Если Python не доверяет сертификату GigaChat, скачайте [корневой сертификат НУЦ](https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt) и укажите полный путь к файлу в `GIGACHAT_CA_BUNDLE_FILE` в .env. При тайм-ауте api.giga.chat можно задать `GIGACHAT_BASE_URL=https://gigachat.devices.sberbank.ru/api/v1`.

## Наблюдения по запуску

В evidence/first-call.txt сохранён необработанный вывод. GigaChat (91 токен, 0,69 с) правильно описал поиск внешних сведений, но неверно расшифровал RAG. Правильное название — Retrieval-Augmented Generation. Успешный вызов API сам по себе не гарантирует точности текста.

Hugging Face вернул HTTP 402. Сравнить задержку и расход токенов двух ответов можно после получения доступа к генерации. Для сдачи потребуется снимок успешного запуска с обоими ответами.


[Результаты и выводы](REFLECTION.md)

[Сохранённые результаты](evidence/)
