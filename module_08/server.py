"""MCP over stdio. Only the local training data is used."""
import json
import re
import sqlite3
from pathlib import Path
from uuid import UUID

from mcp.server.fastmcp import FastMCP

root = Path(__file__).parent
server = FastMCP("shift")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def equipment(filename):
    return {item["id"].upper(): item for item in read(root / "data" / filename)["equipment"]}


registry = equipment("equipment_registry.json")
index = sqlite3.connect(":memory:")
index.execute("CREATE VIRTUAL TABLE docs USING fts5(doc, title, section, body)")
for path in sorted((root / "data/corpus").glob("*.json")):
    doc = read(path)
    for record in doc["records"]:
        index.execute("INSERT INTO docs VALUES (?, ?, ?, ?)",
                      (doc["doc_id"], doc["title"], record["section"], record["text"]))


@server.tool()
def status(code: str) -> dict:
    """Сверить код с НСИ и прочитать оперативный статус."""
    current = equipment("equipment_status.json").get(code)
    if code not in registry or not current:
        return {"error": "Код не найден в реестре или нет статуса"}
    return {"source": "equipment_status.json", "name": registry[code]["name"],
            "status": current["status"], "note": current["note"]}


@server.tool()
def history(code: str) -> dict:
    """Найти карточку и журнал инцидентов."""
    if code not in registry:
        return {"error": "Код не найден в реестре"}
    rows = index.execute("SELECT doc, body FROM docs WHERE title MATCH ?", (f'"{code}"',))
    result = {"events": []}
    for doc, body in rows:
        if doc.startswith("CARD"):
            match = re.search(r"Статус:\s*([^\n]+)", body)
            if match:
                result.update(source=doc, card=match[1].strip())
        elif doc.startswith("INC"):
            result["events"].append({"source": doc, "text": body})
    return result


@server.tool()
def search(query: str) -> dict:
    """Поиск по регламентам с ранжированием BM25."""
    words = re.findall(r"[а-яёa-z]{4,}", query.lower())
    terms = [word for word in words if word[:4] not in {
        "пров", "заяв", "заве", "исто", "стат", "офор", "смен", "рега", "регл",
        "лист", "како", "кото", "если", "нужн", "сейч", "было", "толь", "найд"}]
    if not terms:
        return {"hits": []}
    # Учитываем и префикс для склонений, и совпадение полного слова.
    expr = " OR ".join(f'"{word[:5]}"* OR "{word}"' for word in sorted(set(terms)))
    rows = index.execute("""SELECT doc, section, body FROM docs
                            WHERE docs MATCH ? AND doc LIKE 'REGL-%'
                            ORDER BY rank LIMIT 1""", (expr,))
    return {"hits": [{"source": doc, "section": section, "quote": body}
                     for doc, section, body in rows]}


@server.tool()
def create_ticket(code: str, request_id: str, confirmed: bool) -> dict:
    """Зафиксировать подтверждённый осмотр в локальной базе."""
    fact = status(code)
    if not confirmed or "error" in fact or fact["status"] != history(code).get("card"):
        return {"error": "Запись запрещена. Сверьте статус и согласование"}
    ticket = {"id": str(UUID(request_id)), "code": code, "action": "Осмотр мастером"}
    with sqlite3.connect(root / "tickets.sqlite") as db:
        db.execute("CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY, code TEXT)")
        db.execute("INSERT OR IGNORE INTO tickets VALUES (?, ?)", (ticket["id"], code))
        saved = db.execute("SELECT code FROM tickets WHERE id=?", (ticket["id"],)).fetchone()
        if saved[0] != code:
            return {"error": "Конфликт номера"}
    return ticket


if __name__ == "__main__":
    server.run()
