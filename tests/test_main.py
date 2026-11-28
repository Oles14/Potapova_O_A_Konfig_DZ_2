import subprocess
import sys
from pathlib import Path

import yaml
import pytest


ROOT = Path(__file__).resolve().parents[1]


def run_program(text, output):
    """Запуск программы с передачей данных через stdin."""
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "src.main",
            "--output",
            str(output)
        ],
        input=text.encode("utf-8"),
        capture_output=True,
        cwd=ROOT
    )


def test_yaml_output(tmp_path):
    output = tmp_path / "result.yaml"
    result = run_program("{ PORT = 8080 }", output)

    assert result.returncode == 0
    assert output.exists()
    assert result.stdout == b""

    data = yaml.safe_load(
        output.read_text(encoding="utf-8")
    )

    assert data == {"PORT": 8080}


def test_program_error(tmp_path):
    output = tmp_path / "result.yaml"
    result = run_program("{ PORT = }", output)

    assert result.returncode != 0
    assert not output.exists()
    assert result.stderr


def test_missing_argument():
    result = subprocess.run(
        [sys.executable, "-m", "src.main"],
        capture_output=True,
        cwd=ROOT
    )

    assert result.returncode != 0


def test_unicode_output(tmp_path):
    output = tmp_path / "result.yaml"
    result = run_program("[[Фотография]]", output)

    assert result.returncode == 0

    data = yaml.safe_load(
        output.read_text(encoding="utf-8")
    )

    assert data == "Фотография"


@pytest.mark.parametrize(
    "filename, expected",
    [
        ("server.txt", "SERVER"),
        ("photo.txt", "IMAGE"),
    ]
)
def test_examples(tmp_path, filename, expected):
    source = ROOT / "examples" / filename
    output = tmp_path / "result.yaml"

    text = source.read_text(encoding="utf-8")
    result = run_program(text, output)

    assert result.returncode == 0

    data = yaml.safe_load(
        output.read_text(encoding="utf-8")
    )

    assert expected in data