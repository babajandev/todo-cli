import tempfile
import unittest
from pathlib import Path

import todo


class TestTodoCLI(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_data_file = todo.DATA_FILE
        todo.DATA_FILE = Path(self.temp_dir.name) / "test_tasks.json"

    def tearDown(self):
        todo.DATA_FILE = self.original_data_file
        self.temp_dir.cleanup()

    def test_add_and_load_task(self):
        todo.cmd_add("Python öwrenmek", priority="high")
        tasks = todo.load_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Python öwrenmek")
        self.assertEqual(tasks[0]["priority"], "high")
        self.assertFalse(tasks[0]["done"])

    def test_done_and_clear(self):
        todo.cmd_add("Birinji iş")
        todo.cmd_add("Ikinji iş")
        todo.cmd_done(1)
        tasks = todo.load_tasks()
        self.assertTrue(tasks[0]["done"])
        self.assertFalse(tasks[1]["done"])

        todo.cmd_clear_done()
        remaining = todo.load_tasks()
        self.assertEqual(len(remaining), 1)
        self.assertEqual(remaining[0]["title"], "Ikinji iş")

    def test_delete_task(self):
        todo.cmd_add("Pozuljak iş")
        todo.cmd_delete(1)
        self.assertEqual(todo.load_tasks(), [])


if __name__ == "__main__":
    unittest.main()