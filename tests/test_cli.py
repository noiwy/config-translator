"""Тесты интерфейса командной строки транслятора."""

import yaml

from src.cli import EXIT_ERROR, EXIT_OK, main


def test_cli_converts_file_to_yaml(tmp_path):
    """Проверяет конвертацию файла конфигурации в YAML."""
    src_file = tmp_path / "input.conf"
    out_file = tmp_path / "out" / "result.yaml"
    src_file.write_text(
        "let block = $[ speed: 3.5 ]\n"
        "$[ primary: #(block), backup: #(block), ]\n",
        encoding="utf-8",
    )

    code = main(["-i", str(src_file), "-o", str(out_file)])
    raw_yaml = out_file.read_text(encoding="utf-8")
    expected = {
        "primary": {"speed": 3.5},
        "backup": {"speed": 3.5},
    }

    assert code == EXIT_OK
    assert "&id" not in raw_yaml
    assert yaml.safe_load(raw_yaml) == expected


def test_cli_syntax_error(tmp_path, capsys):
    """Проверяет код возврата и сообщение при ошибке синтаксиса."""
    src_file = tmp_path / "broken.conf"
    out_file = tmp_path / "result.yaml"
    src_file.write_text("$[ broken: 123 ]", encoding="utf-8")

    code = main(["-i", str(src_file), "-o", str(out_file)])
    captured = capsys.readouterr()

    assert code == EXIT_ERROR
    assert "Ошибка" in captured.err
    assert not out_file.exists()


def test_cli_missing_input_file(tmp_path, capsys):
    """Проверяет обработку отсутствующего входного файла."""
    missing = tmp_path / "missing.conf"
    out_file = tmp_path / "result.yaml"

    code = main(["-i", str(missing), "-o", str(out_file)])
    captured = capsys.readouterr()

    assert code == EXIT_ERROR
    assert "Ошибка" in captured.err
