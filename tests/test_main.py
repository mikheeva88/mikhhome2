"""Тесты транслятора учебного конфигурационного языка (вариант 18)."""

import unittest

import pyparsing as pp

from src.main import Translator


def translate(text):
    """Перевести текст новым транслятором (с пустой таблицей констант)."""
    return Translator().translate(text)


class TestValues(unittest.TestCase):
    """Числа, строки и словари."""

    def test_number(self):
        """Число."""
        self.assertEqual(translate("42"), 42)

    def test_string(self):
        """Строка в одинарных кавычках."""
        self.assertEqual(translate("'Это строка'"), "Это строка")

    def test_empty_dict(self):
        """Пустой словарь."""
        self.assertEqual(translate("{ }"), {})

    def test_dict(self):
        """Словарь с числом и строкой."""
        text = "{ port -> 80. host -> 'localhost'. }"
        self.assertEqual(translate(text), {"port": 80, "host": "localhost"})

    def test_nested_dict(self):
        """Словарь внутри словаря внутри словаря."""
        text = "{ a -> { b -> { c -> 1. }. }. }"
        self.assertEqual(translate(text), {"a": {"b": {"c": 1}}})

    def test_names(self):
        """Имена из строчных букв и подчёркиваний."""
        self.assertEqual(translate("{ _max_size -> 1. }"), {"_max_size": 1})

    def test_multiline(self):
        """Словарь на нескольких строках."""
        text = "{\n    a -> 1.\n    b -> 2.\n}"
        self.assertEqual(translate(text), {"a": 1, "b": 2})


class TestSyntaxErrors(unittest.TestCase):
    """Синтаксические ошибки."""

    def check_error(self, text):
        """Проверить, что текст вызывает синтаксическую ошибку."""
        with self.assertRaises(pp.ParseBaseException):
            translate(text)

    def test_missing_dot(self):
        """Нет точки после значения."""
        self.check_error("{ a -> 1 }")

    def test_missing_brace(self):
        """Нет закрывающей скобки словаря."""
        self.check_error("{ a -> 1.")

    def test_bad_name(self):
        """Имя с большой буквой."""
        self.check_error("{ A -> 1. }")

    def test_unclosed_string(self):
        """Незакрытая строка."""
        self.check_error("{ a -> 'abc. }")

    def test_empty_input(self):
        """Пустой ввод."""
        self.check_error("")


if __name__ == "__main__":
    unittest.main()
