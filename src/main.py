"""Транслятор учебного конфигурационного языка (вариант 18) в JSON."""

import json
import math
import operator
import sys

import pyparsing as pp

OPERATIONS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}


class TranslateError(Exception):
    """Ошибка вычисления: неизвестная константа, деление на ноль и т.п."""


def check_number(value):
    """Проверить, что значение — число, и вернуть его."""
    if not isinstance(value, (int, float)):
        raise TranslateError(f"ожидалось число, получено: {value!r}")
    return value


def apply_operation(left, sign, right):
    """Выполнить одну арифметическую операцию над двумя числами."""
    left = check_number(left)
    right = check_number(right)
    if sign == "/" and not right:
        raise TranslateError("деление на ноль")
    return OPERATIONS[sign](left, right)


def fold_operations(tokens):
    """Вычислить цепочку операций одного приоритета слева направо."""
    items = tokens[0]
    result = items[0]
    for sign, right in zip(items[1::2], items[2::2]):
        result = apply_operation(result, sign, right)
    return result


def call_sqrt(tokens):
    """Вычислить функцию sqrt()."""
    try:
        return math.sqrt(check_number(tokens[0]))
    except ValueError:
        raise TranslateError("sqrt() от отрицательного числа")


def call_max(tokens):
    """Вычислить функцию max() от одного или нескольких чисел."""
    return max(check_number(value) for value in tokens)


def make_dict(tokens):
    """Собрать словарь из пар «имя -> значение»."""
    return [{name: value for name, value in tokens[0]}]


class Translator:
    """Строит грамматику языка и хранит объявленные константы."""

    def __init__(self):
        """Создать пустую таблицу констант и парсер."""
        self.constants = {}
        self.parser = self.build_parser()

    def lookup(self, tokens):
        """Вернуть значение константы по имени."""
        name = tokens[0]
        if name not in self.constants:
            raise TranslateError(f"неизвестная константа: {name}")
        return [self.constants[name]]

    def declare(self, tokens):
        """Запомнить константу «значение -> имя»."""
        value, name = tokens
        self.constants[name] = value
        return []

    def build_expression(self, name):
        """Грамматика константного выражения в инфиксной форме."""
        expr = pp.Forward()
        number = pp.Regex(r"\d+").set_parse_action(lambda t: int(t[0]))
        left, right = pp.Suppress("("), pp.Suppress(")")
        sqrt = pp.Suppress(pp.Keyword("sqrt")) + left - expr - right
        maximum = pp.Suppress(pp.Keyword("max")) + left
        maximum = maximum - pp.DelimitedList(expr) - right
        constant = name.copy().set_parse_action(self.lookup)
        operand = (
            sqrt.set_parse_action(call_sqrt)
            | maximum.set_parse_action(call_max)
            | number
            | constant
        )
        expr <<= pp.infix_notation(operand, [
            (pp.one_of("* /"), 2, pp.OpAssoc.LEFT, fold_operations),
            (pp.one_of("+ -"), 2, pp.OpAssoc.LEFT, fold_operations),
        ])
        return pp.Suppress("$(") - expr - pp.Suppress(")")

    def build_parser(self):
        """Грамматика всего языка: константы, затем значение."""
        name = pp.Regex(r"[_a-z]+")
        number = pp.Regex(r"\d+").set_parse_action(lambda t: int(t[0]))
        string = pp.QuotedString("'")
        value = pp.Forward()
        entry = pp.Group(name + pp.Suppress("->") - value - pp.Suppress("."))
        dictionary = pp.Suppress("{") + pp.Group(pp.ZeroOrMore(entry))
        dictionary += pp.Suppress("}")
        value <<= (
            self.build_expression(name)
            | number
            | string
            | dictionary.set_parse_action(make_dict)
        )
        declaration = value + pp.Suppress("->") - name
        declaration.set_parse_action(self.declare)
        return pp.ZeroOrMore(declaration) + value

    def translate(self, text):
        """Перевести текст конфигурации в объект Python."""
        return self.parser.parse_string(text, parse_all=True)[0]


def main():
    """Прочитать конфигурацию из stdin и вывести JSON в stdout."""
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    text = sys.stdin.read()
    try:
        result = Translator().translate(text)
    except pp.ParseBaseException as error:
        print(f"Синтаксическая ошибка: строка {error.lineno}, "
              f"столбец {error.col}", file=sys.stderr)
        print(error.line, file=sys.stderr)
        return 1
    except TranslateError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
