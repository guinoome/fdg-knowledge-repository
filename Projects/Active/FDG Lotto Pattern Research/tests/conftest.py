import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lotto_lab.game import GameSpec, load_game  # noqa: E402


@pytest.fixture(scope="session")
def game():
    return load_game(ROOT / "config" / "ul658.json")


@pytest.fixture(scope="session")
def small_game():
    return GameSpec("TEST-3-10", "test 3/10", 10, 3, 1.0, 0.0, 1e9, {})
