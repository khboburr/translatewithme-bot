import importlib.util
import os
from pathlib import Path


def load_bot(tmp_path):
    os.environ["DB_PATH"] = str(tmp_path / "test.db")
    spec = importlib.util.spec_from_file_location("bot", Path(__file__).resolve().parent / "bot.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_parse_command(tmp_path):
    bot = load_bot(tmp_path)
    assert bot.parse_command("/ru Hello") == ("ru", "Hello")
    assert bot.parse_command("/zc hello") == ("zh-cn", "hello")
    assert bot.parse_command("/xx hello") is None
    assert bot.parse_command("/ru") is None
