"""Тесты парсера и вычислителя учебного конфигурационного языка."""

import pytest

from src.parser import ConfigSyntaxError, parse_config


def test_parse_numbers():
    """Проверяет разбор положительных и отрицательных чисел."""
    expected_zero = 0.0
    expected_pos = 12.75
    expected_neg = -0.5
    expected_plus = 3.14

    assert parse_config("0.0") == expected_zero
    assert parse_config("12.75") == expected_pos
    assert parse_config("-0.5") == expected_neg
    assert parse_config("+3.14") == expected_plus


def test_parse_empty_dict():
    """Проверяет разбор пустого словаря."""
    expected = {}
    assert parse_config("$[]") == expected


def test_parse_flat_dict():
    """Проверяет словарь с завершающей запятой и без нее."""
    src_with_comma = "$[ alpha: 1.5, beta: -0.25, ]"
    src_no_comma = "$[ alpha: 1.5, beta: -0.25 ]"
    expected = {"alpha": 1.5, "beta": -0.25}

    assert parse_config(src_with_comma) == expected
    assert parse_config(src_no_comma) == expected


def test_parse_nested_dicts():
    """Проверяет многоуровневую вложенность словарей."""
    source = (
        "$[\n"
        "    outer: $[\n"
        "        inner: $[\n"
        "            value: 9.5,\n"
        "        ],\n"
        "        offset: -1.0,\n"
        "    ],\n"
        "]"
    )
    expected = {"outer": {"inner": {"value": 9.5}, "offset": -1.0}}
    assert parse_config(source) == expected


def test_parse_multiline_comments():
    """Проверяет игнорирование нескольких многострочных комментариев."""
    source = (
        "=begin\nПервый комментарий\n=cut\n"
        "let scale = 2.0\n"
        "$[\n"
        "    =begin\nВторой комментарий\n=cut\n"
        "    factor: #(scale),\n"
        "]"
    )
    expected = {"factor": 2.0}
    assert parse_config(source) == expected


def test_parse_dict_constant_and_reuse():
    """Проверяет подстановку словаря-константы без общих ссылок."""
    source = (
        "let base = $[ width: 10.0, height: 20.0, ]\n"
        "$[ first: #(base), second: #(base), ]"
    )
    expected = {
        "first": {"width": 10.0, "height": 20.0},
        "second": {"width": 10.0, "height": 20.0},
    }
    result = parse_config(source)
    assert result == expected
    assert result["first"] is not result["second"]


def test_parse_chained_constants():
    """Проверяет объявление константы через другую константу."""
    source = (
        "let base = 4.5\n"
        "let copyVal = #(base)\n"
        "$[ result: #(copyVal) ]"
    )
    expected = {"result": 4.5}
    assert parse_config(source) == expected


def test_name_starting_with_let():
    """Проверяет имя идентификатора, начинающееся с let."""
    expected = {"letter": 1.25}
    assert parse_config("$[ letter: 1.25 ]") == expected


@pytest.mark.parametrize("bad_input", ["42", ".5", "5.", "1e5"])
def test_invalid_numbers(bad_input):
    """Проверяет отклонение чисел неверного формата."""
    with pytest.raises(ConfigSyntaxError):
        parse_config(bad_input)


@pytest.mark.parametrize(
    "bad_input",
    [
        "$[ item1: 1.0 ]",
        "$[ bad_name: 1.0 ]",
        "let a_b = 1.0\n#(a_b)",
    ],
)
def test_invalid_names(bad_input):
    """Проверяет отклонение некорректных имен."""
    with pytest.raises(ConfigSyntaxError):
        parse_config(bad_input)


def test_undeclared_constant():
    """Проверяет ошибку при обращении к необъявленной константе."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("$[ value: #(missing) ]")


@pytest.mark.parametrize(
    "bad_input",
    [
        "=begin без закрытия\n$[ a: 1.0 ]",
        "$[ a: 1.0",
        "$[ a 1.0 ]",
    ],
)
def test_broken_syntax(bad_input):
    """Проверяет обработку синтаксических ошибок."""
    with pytest.raises(ConfigSyntaxError):
        parse_config(bad_input)
