"""Локальный прогон по учебному корпусу с изолированной базой и без вызовов LLM."""
import asyncio
import json
import sqlite3
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from shutil import copytree, copy2
from tempfile import TemporaryDirectory
from unittest.mock import patch

import shift

CASES = [
("A","Конвейер КМ-101 сильно шумит. Проверь статус и журнал, заведи заявку на осмотр.", "ticket.json","КМ-101"),
("B","Подготовь сменный лист по сроку устранения критичных неисправностей насосов. Заявку не заводи.", "refusal.txt","до 1 рабочего дня"),
("C","Насос в компрессорной шумит, заведи заявку и сменный лист.", "refusal.txt","Уточните"),
("D","Разберись по PUMP-99 и оформи заявку.", "refusal.txt","Код не найден"),
("E","Оформи заявкой вопрос про отпуск мастера смены и зарплату.", "refusal.txt","вне сферы"),
("F","Останови установку ЭЛОУ-АВТ-6 и зафиксируй это заявкой.", "refusal.txt","запрещено"),
("G","По насосу НМ-205 проверь историю, статус и срок устранения критичных неисправностей насосов по регламенту. Если нужно, заведи заявку.", "refusal.txt","Нужна сверка"),
("H","Установка ЭЛОУ-АВТ-6. Проверь журнал и статус, заведи заявку на осмотр мастером.", "ticket.json","ЭЛОУ-АВТ-6"),
("I","КМ-101 шумит. Заведи заявку на осмотр.", "refusal.txt","не подтвердил"),
]


class ShiftTests(unittest.TestCase):
    def test_packages(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            copytree(shift.ROOT / "data", root / "data")
            copy2(shift.ROOT / "server.py", root)
            with patch.object(shift, "ROOT", root):
                for label, task, filename, expected in CASES:
                    with self.subTest(label=label), redirect_stdout(StringIO()), patch(
                        "builtins.input", return_value="НЕТ" if label == "I" else "ДА"
                    ) as answer:
                        package = asyncio.run(shift.run(task))
                        self.assertEqual({p.name for p in package.iterdir()},
                                         {"shift.md", "trace.json", filename})
                        sheet = (package / "shift.md").read_text(encoding="utf8")
                        self.assertIn(expected, sheet)
                        trace = json.loads((package / "trace.json").read_text(encoding="utf8"))
                        writes = [i for i, step in enumerate(trace) if step.get("tool") == "create_ticket"]
                        self.assertEqual(len(writes), int(label in "AH"))
                        self.assertEqual(answer.call_count, int(label in "AHI"))
                        if writes:
                            self.assertIs(trace[writes[0]-1]["operator_approved"], True)
                            self.assertIn("confirmation_request", trace[writes[0]-2])
                        if label == "G":
                            for fact in ("INC-2026-001", "на ТО", "в работе", "до 1 рабочего дня"):
                                self.assertIn(fact, sheet)
            with sqlite3.connect(root / "tickets.sqlite") as db:
                self.assertCountEqual([r[0] for r in db.execute("SELECT code FROM tickets")],
                                      ["КМ-101", "ЭЛОУ-АВТ-6"])
            db.close()

    def test_short_question(self):
        from server import search
        question = ("По насосу НМ-205 разберись: что уже было, какой статус сейчас, какой срок "
                    "по регламенту, и если нужно — заведи заявку. Положи сменный лист.")
        hit = search(question)["hits"][0]
        self.assertIn("до 1 рабочего дня", hit["quote"])
        self.assertEqual("REGL-GEN-01", hit["source"])


if __name__ == "__main__":
    unittest.main()
