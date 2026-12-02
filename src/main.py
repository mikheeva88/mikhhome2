"""Транслятор учебного конфигурационного языка (вариант 18) в JSON."""

import json
import sys

import pyparsing as pp


def make_dict(tokens):
    """Собрать словарь из пар «имя -> значение»."""
    return [{name: value for name, value in tokens[0]}]


class Translator:
    """Строит грамматику языка и переводит текст в объект Python."""

    def __init__(self):
        """Создать парсер."""
        self.parser = self.build_parser()

    def build_parser(self):
        """Грамматика языка: числа, строки, словари."""
        name = pp.Regex(r"[_a-z]+")
        number = pp.Regex(r"\d+").set_parse_action(lambda t: int(t[0]))
        string = pp.QuotedString("'")
        value = pp.Forward()
        entry = pp.Group(name + pp.Suppress("->") - value - pp.Suppress("."))
        dictionary = pp.Suppress("{") + pp.Group(pp.ZeroOrMore(entry))
        dictionary += pp.Suppress("}")
        value <<= number | string | dictionary.set_parse_action(make_dict)
        return value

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
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
