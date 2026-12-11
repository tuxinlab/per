from utils.strings import trim


def test_ascii_whitespace():
    assert trim("  hello  ") == "hello"


def test_tabs_and_newlines():
    assert trim("\t hello \n") == "hello"


def test_only_whitespace():
    assert trim("   ") == ""
