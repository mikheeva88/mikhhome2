"""Тесты транслятора учебного конфигурационного языка (вариант 18)."""

import unittest

import pyparsing as pp

from src.main import TranslateError, Translator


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


class TestConstants(unittest.TestCase):
    """Объявление констант и их использование."""

    def test_number_constant(self):
        """Числовая константа."""
        self.assertEqual(translate("5 -> x { a -> $(x). }"), {"a": 5})

    def test_string_constant(self):
        """Строковая константа."""
        self.assertEqual(translate("'hi' -> s $(s)"), "hi")

    def test_dict_constant(self):
        """Константа-словарь, подставленная во вложенный словарь."""
        text = "{ x -> 1. } -> d { a -> { b -> $(d). }. }"
        self.assertEqual(translate(text), {"a": {"b": {"x": 1}}})

    def test_constant_from_expression(self):
        """Константа, вычисленная через другую константу."""
        text = "2 -> a $(a * 10) -> b $(b + 1)"
        self.assertEqual(translate(text), 21)

    def test_unknown_constant(self):
        """Неизвестная константа — ошибка."""
        with self.assertRaises(TranslateError):
            translate("{ a -> $(nope). }")


class TestExpressions(unittest.TestCase):
    """Константные выражения $( ... )."""

    def test_operations(self):
        """Сложение, вычитание, умножение, деление."""
        text = "{ a -> $(2 + 3). b -> $(7 - 2). c -> $(4 * 5). d -> $(9 / 2). }"
        self.assertEqual(
            translate(text), {"a": 5, "b": 5, "c": 20, "d": 4.5}
        )

    def test_priority(self):
        """Умножение выполняется раньше сложения."""
        self.assertEqual(translate("$(2 + 3 * 4)"), 14)

    def test_brackets(self):
        """Скобки меняют порядок вычислений."""
        self.assertEqual(translate("$((2 + 3) * 4)"), 20)

    def test_left_to_right(self):
        """Операции одного приоритета — слева направо."""
        self.assertEqual(translate("$(10 - 4 - 3)"), 3)

    def test_sqrt(self):
        """Функция sqrt()."""
        self.assertEqual(translate("$(sqrt(16))"), 4.0)

    def test_max(self):
        """Функция max() от нескольких аргументов."""
        self.assertEqual(translate("$(max(3, 9, 4))"), 9)

    def test_nested_functions(self):
        """Функции внутри функций и выражений."""
        text = "9 -> n $(max(sqrt(n), 1) + max(2, n - 10) * 2)"
        self.assertEqual(translate(text), 7.0)

    def test_division_by_zero(self):
        """Деление на ноль — ошибка."""
        with self.assertRaises(TranslateError):
            translate("$(5 / 0)")

    def test_sqrt_negative(self):
        """sqrt() от отрицательного числа — ошибка."""
        with self.assertRaises(TranslateError):
            translate("$(sqrt(0 - 1))")

    def test_string_in_arithmetic(self):
        """Строка в арифметике — ошибка."""
        with self.assertRaises(TranslateError):
            translate("'a' -> s $(s + 1)")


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

    def test_bad_expression(self):
        """Незаконченное выражение."""
        self.check_error("$(2 + )")

    def test_sqrt_two_arguments(self):
        """У sqrt() ровно один аргумент."""
        self.check_error("$(sqrt(4, 9))")

    def test_max_without_arguments(self):
        """У max() должен быть хотя бы один аргумент."""
        self.check_error("$(max())")

    def test_empty_input(self):
        """Пустой ввод."""
        self.check_error("")


if __name__ == "__main__":
    unittest.main()
