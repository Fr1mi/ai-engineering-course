# Модуль 7 — LLM-агенты и tool use (занятия 13–14)

Агент на GigaChat: модель получает задачу и набор инструментов, а порядок
действий выбирает сама — цикл ReAct «мысль → действие → наблюдение».
Read-инструменты агент вызывает свободно, write-инструмент `create_ticket` —
только после явного подтверждения человеком. Занятие 14 — проверка агентного
поведения на пяти контрольных сценариях.

## Файлы

| Файл | Занятие | Что делает |
|---|---|---|
| `tool_use_native.py` | 13 | Агент: три инструмента + цикл ReAct с лимитом шагов и подтверждением человека |
| `agent_eval.py` | 14 | Прогон 5 контрольных сценариев, таблица результатов в `RESULTS.md` |
| `tools_stub.py` | — | Заглушка инструментов Модуля 6 (менять не нужно). Контракты: `get_equipment_status(equipment_id) -> dict`, `create_incident(equipment_id, summary, severity) -> dict` |
| `rag_stub.py` | — | Заглушка поиска Модуля 4 (та же, что в Модуле 5; менять не нужно). Контракт: `answer(question) -> {"answer", "sources"}` |
| `rag_adapter.py` | — | Мост к настоящему RAG Модуля 4 (менять не нужно): тот же контракт `answer(question)` поверх `module_04/rag_assistant.py` |
| `data/equipment_registry.json` | — | Реестр оборудования (копия из Модуля 2) |
| `data/scenarios.json` | 14 | 5 контрольных сценариев проверки |
| `data/tickets.jsonl` | 13–14 | Хранилище заявок — создаётся прогоном `create_ticket` |
| `data/incidents_store.jsonl` | — | Хранилище инцидентов заглушки Модуля 6 — создаётся прогоном `create_incident` |
| `RESULTS.md` | 14 | Таблица прогона сценариев — создаётся `agent_eval.py` |
| `test_controls.py` | 14 | Локальные тесты отказа и лимита шагов |

## Установка

```powershell
# из корня репозитория, с активированным .venv
pip install -r module_07/requirements.txt
```

По умолчанию работает локальный поиск rag_stub и учебный реестр tools_stub. Для дополнительного опыта с реальной базой сначала установите зависимости модуля 4 и выполните в нём `python ingestion.py --embedded`. Закройте другие процессы, использующие этот индекс. Затем в PowerShell из каталога module_07 выполните

```powershell
$env:USE_COURSE_RAG = '1'
python -c "from tool_use_native import search_docs, DEMO_TASKS; print(search_docs.invoke({'question': DEMO_TASKS[1]}))"
Remove-Item Env:USE_COURSE_RAG
```

[Проверка поиска по базе](evidence/real_rag.json) и [сравнение с исходным вариантом](REFLECTION.md). Флаг меняет только поиск по документации. Источником оперативного статуса остаётся учебный реестр.

## Запуск

```powershell
cd module_07
python tools_stub.py              # посмотреть, как отвечают инструменты (без ключей)
python rag_stub.py                # посмотреть, как отвечает заглушка базы (без ключей)
python tool_use_native.py         # Занятие 13: агент на двух демо-задачах (нужен ключ GigaChat)
python agent_eval.py              # Занятие 14: 5 сценариев + RESULTS.md (нужен ключ)
```

## Проверка

Использованы gigachat 0.2.4 и модель GigaChat-2. Ключ читается из локального файла .env.
Команда `python -m unittest test_controls` выполняется без API. Повторный запуск agent_eval.py перезаписывает RESULTS.md и создаёт учебные заявки с автоматическим согласием.
[Разбор результатов](REFLECTION.md).


Для обращения к GigaChat скопируйте шаблон [.env.example](.env.example) в файл `.env` в каталоге модуля и укажите ключ локально. Если файл уже есть, проверьте переменные без перезаписи.

[Результаты и выводы](RESULTS.md)

[Сохранённые результаты](evidence/)
