from pathlib import Path
from math import isfinite

from lark import Lark, Transformer, v_args
from lark.exceptions import UnexpectedInput, VisitError


GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")


class ConfigError(ValueError):
    """Ошибка конфигурационного языка."""


@v_args(inline=True)
class ConfigTransformer(Transformer):
    """Преобразование дерева разбора в данные Python."""

    def __init__(self):
        super().__init__()
        self.constants = {}

    def number(self, token):
        """Преобразование числового значения."""
        text = str(token)

        if any(symbol in text for symbol in ".eE"):
            value = float(text)

            if not isfinite(value):
                raise ConfigError("Число вне допустимого диапазона")

            return value

        return int(text)

    def string(self, token):
        """Удаление внешних скобок строки."""
        return str(token)[2:-2]

    def pair(self, name, value):
        """Создание пары ключ-значение."""
        return str(name), value

    def dictionary(self, *pairs):
        """Создание словаря."""
        result = {}

        for name, value in pairs:
            if name in result:
                raise ConfigError(f"Повторяющийся ключ: {name}")

            result[name] = value

        return result

    def constant(self, name, value):
        """Сохранение объявленной константы."""
        name = str(name)

        if name in self.constants:
            raise ConfigError(f"Константа {name} уже объявлена")

        self.constants[name] = value

    def reference(self, name):
        """Получение значения константы."""
        name = str(name)

        if name not in self.constants:
            raise ConfigError(f"Константа {name} не объявлена")

        return self.constants[name]

    def start(self, *items):
        """Возвращение итоговой конфигурации."""
        return items[-1]


def parse_config(text):
    """Разбор текста учебного конфигурационного языка."""
    grammar = GRAMMAR_PATH.read_text(encoding="utf-8")

    parser = Lark(
        grammar,
        parser="lalr",
        maybe_placeholders=False
    )

    try:
        tree = parser.parse(text)
        return ConfigTransformer().transform(tree)

    except UnexpectedInput as error:
        context = error.get_context(text)

        raise ConfigError(
            f"Синтаксическая ошибка: строка {error.line}, "
            f"столбец {error.column}\n{context}"
        ) from error

    except VisitError as error:
        raise ConfigError(str(error.orig_exc)) from error