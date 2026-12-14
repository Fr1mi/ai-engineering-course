"""Автономная проверка отказа от записи и завершения по лимиту."""
import unittest
from unittest.mock import Mock, patch

from langchain_core.messages import AIMessage

import tool_use_native as agent


def request(name):
    return AIMessage(content="", tool_calls=[{"name": name, "args": {}, "id": "example"}])


class AgentControls(unittest.TestCase):
    @patch.object(agent, "execute_tool")
    def test_decline(self, execute):
        model = Mock()
        model.bind_tools.return_value.invoke.side_effect = [
            request("create_ticket"), AIMessage(content="Запись отменена")
        ]
        _, stats = agent.run_agent("Осмотр КМ-101", llm=model,
                                   confirm=lambda *_: False, verbose=False)
        execute.assert_not_called()
        self.assertEqual(stats["confirmations"], 1)
        self.assertEqual(stats["stop"], "ответ")

    @patch.object(agent, "execute_tool", return_value={})
    def test_limit(self, execute):
        model = Mock()
        model.bind_tools.return_value.invoke.return_value = request("search_docs")
        _, stats = agent.run_agent("Поиск", llm=model, verbose=False)
        self.assertEqual(execute.call_count, agent.MAX_STEPS)
        self.assertEqual(stats["stop"], "лимит шагов")


if __name__ == "__main__":
    unittest.main()
