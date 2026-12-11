"""Интерфейс командной строки для транслятора конфигураций."""

import argparse
from pathlib import Path
import sys

import yaml

from src.parser import ConfigSyntaxError, parse_config

EXIT_OK = 0
EXIT_ERROR = 1


def build_arg_parser():
    """Создает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в YAML."
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Путь к входному файлу конфигурации.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Путь к выходному файлу YAML.",
    )
    return parser


def convert_file(input_path, output_path):
    """Читает входной файл, разбирает его и сохраняет результат в YAML."""
    source = Path(input_path).read_text(encoding="utf-8")
    data = parse_config(source)
    output_text = yaml.safe_dump(
        data,
        allow_unicode=True,
        sort_keys=False,
    )
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(output_text, encoding="utf-8")


def main(argv=None):
    """Точка входа CLI-приложения."""
    args = build_arg_parser().parse_args(argv)
    try:
        convert_file(args.input, args.output)
    except (ConfigSyntaxError, OSError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
