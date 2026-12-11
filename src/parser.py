"""Парсер и вычислитель учебного конфигурационного языка."""

import copy
from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput, VisitError

GRAMMAR = r"""
start: const_decl* value
const_decl: _LET name "=" value
?value: number
      | dict_obj
      | const_ref
dict_obj: "$[" [pair ("," pair)* ","?] "]"
pair: name ":" value
const_ref: "#(" name ")"
name: NAME
number: NUMBER

_LET: /\blet\b/
NAME: /[a-zA-Z]+/
NUMBER: /[+-]?\d+\.\d+/
COMMENT: /=begin[\s\S]*?=cut/
WS: /\s+/

%ignore COMMENT
%ignore WS
"""


class ConfigSyntaxError(Exception):
    """Ошибка синтаксиса или вычисления константы."""


class ConfigTransformer(Transformer):
    """Преобразователь дерева разбора в структуры Python."""

    def __init__(self):
        """Инициализирует хранилище констант."""
        super().__init__()
        self._constants = {}

    def name(self, items):
        """Извлекает строковое имя идентификатора."""
        (token,) = items
        return str(token)

    def number(self, items):
        """Преобразует токен числа в float."""
        (token,) = items
        return float(token)

    def pair(self, items):
        """Формирует пару ключ-значение для словаря."""
        key, val = items
        return key, val

    def dict_obj(self, items):
        """Собирает словарь из списка пар."""
        return dict(item for item in items if item is not None)

    def const_decl(self, items):
        """Сохраняет объявленную константу."""
        const_name, val = items
        self._constants[const_name] = val
        return None

    def const_ref(self, items):
        """Подставляет значение ранее объявленной константы."""
        (const_name,) = items
        if const_name not in self._constants:
            raise ConfigSyntaxError(
                f"Необъявленная константа: {const_name}"
            )
        return copy.deepcopy(self._constants[const_name])

    def start(self, items):
        """Возвращает корневое значение конфигурации."""
        *_, root = items
        return root


def build_parser():
    """Создает экземпляр LALR-парсера для грамматики."""
    return Lark(GRAMMAR, parser="lalr")


def parse_config(text):
    """Разбирает текст конфигурации и возвращает данные Python."""
    parser = build_parser()
    try:
        tree = parser.parse(text)
        return ConfigTransformer().transform(tree)
    except VisitError as err:
        raise ConfigSyntaxError(str(err.orig_exc)) from err
    except UnexpectedInput as err:
        msg = (
            f"Синтаксическая ошибка: строка {err.line}, "
            f"столбец {err.column}"
        )
        raise ConfigSyntaxError(msg) from err
