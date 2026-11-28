import pytest

from src.parser import parse_config, ConfigError


@pytest.mark.parametrize(
    "text, expected",
    [
        ("42", 42),
        ("0", 0),
        ("-15", -15),
        ("3.14", 3.14),
        ("-0.5", -0.5),
        (".25", 0.25),
        ("1.", 1.0),
        ("1e3", 1000.0),
        ("2E+2", 200.0),
        ("2e-2", 0.02),
        ("-.5", -0.5),
        ("1.5e2", 150.0),
    ]
)
def test_number(text, expected):
    assert parse_config(text) == expected


def test_string():
    assert parse_config("[[Привет мир]]") == "Привет мир"


def test_empty_string():
    assert parse_config("[[]]") == ""


def test_comment():
    text = '" Комментарий\n42'
    assert parse_config(text) == 42


def test_inline_comment():
    text = '42 " Комментарий'
    assert parse_config(text) == 42


def test_quote_in_string():
    text = '[[Текст " внутри строки]]'
    assert parse_config(text) == 'Текст " внутри строки'


def test_dictionary():
    text = "{ PORT = 8080, HOST = [[localhost]] }"

    expected = {
        "PORT": 8080,
        "HOST": "localhost"
    }

    assert parse_config(text) == expected


def test_empty_dictionary():
    assert parse_config("{}") == {}


def test_nested_dictionary():
    text = "{ SERVER = { PORT = 8080 } }"

    expected = {
        "SERVER": {
            "PORT": 8080
        }
    }

    assert parse_config(text) == expected


def test_deep_nesting():
    text = "{ A = { B = { C = 10 } } }"

    expected = {
        "A": {
            "B": {
                "C": 10
            }
        }
    }

    assert parse_config(text) == expected


def test_number_constant():
    text = "set PORT = 8080\n^(PORT)"
    assert parse_config(text) == 8080


def test_string_constant():
    text = "set HOST = [[localhost]]\n^(HOST)"
    assert parse_config(text) == "localhost"


def test_dictionary_constant():
    text = "set DATA = { SIZE = 100 }\n^(DATA)"
    assert parse_config(text) == {"SIZE": 100}


def test_nested_constant():
    text = """
    set PORT = 8080
    {
        SERVER = {
            PORT = ^(PORT)
        }
    }
    """

    expected = {
        "SERVER": {
            "PORT": 8080
        }
    }

    assert parse_config(text) == expected


def test_multiple_constants():
    text = """
    set WIDTH = 6000
    set HEIGHT = 4000
    { WIDTH = ^(WIDTH), HEIGHT = ^(HEIGHT) }
    """

    expected = {
        "WIDTH": 6000,
        "HEIGHT": 4000
    }

    assert parse_config(text) == expected


def test_constant_reference():
    text = """
    set A = 10
    set B = ^(A)
    ^(B)
    """

    assert parse_config(text) == 10


def test_undefined_constant():
    with pytest.raises(ConfigError, match="не объявлена"):
        parse_config("^(UNKNOWN)")


def test_duplicate_constant():
    text = "set A = 1\nset A = 2\n^(A)"

    with pytest.raises(ConfigError, match="уже объявлена"):
        parse_config(text)


def test_duplicate_key():
    with pytest.raises(ConfigError, match="Повторяющийся"):
        parse_config("{ A = 1, A = 2 }")


def test_constants_are_isolated():
    parse_config("set A = 10\n^(A)")

    with pytest.raises(ConfigError, match="не объявлена"):
        parse_config("^(A)")


def test_number_overflow():
    with pytest.raises(ConfigError, match="диапазона"):
        parse_config("1e999")


@pytest.mark.parametrize(
    "text",
    [
        "{ PORT = 8080",
        "{ port = 8080 }",
        "{ PORT1 = 8080 }",
        "{ MY_PORT = 8080 }",
        "{ A = 1 B = 2 }",
        "{ A : 1 }",
        "[[Незакрытая строка",
        "+10",
        "1e",
        ".",
        "[1, 2, 3]",
        "set A 10\n^(A)",
        "^(A",
        "",
    ]
)
def test_syntax_error(text):
    with pytest.raises(ConfigError, match="Синтаксическая ошибка"):
        parse_config(text)