import argparse
import sys
from pathlib import Path

import yaml

from src.parser import parse_config, ConfigError


def get_args():
    """Получение аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Преобразование конфигурации в YAML"
    )

    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Путь к выходному YAML-файлу"
    )

    return parser.parse_args()


def main():
    """Запуск преобразования конфигурации."""
    args = get_args()

    try:
        text = sys.stdin.buffer.read().decode("utf-8-sig")
        data = parse_config(text)

        output = yaml.safe_dump(
            data,
            allow_unicode=True,
            sort_keys=False,
            default_flow_style=False
        )

        Path(args.output).write_text(
            output,
            encoding="utf-8"
        )

    except (ConfigError, OSError, UnicodeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())