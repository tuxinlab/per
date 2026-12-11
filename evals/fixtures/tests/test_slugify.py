from src.slugify import slugify


def test_basic_ascii():
    assert slugify("Hello World") == "hello-world"


def test_lowercases_and_trims():
    assert slugify("  Hello World  ") == "hello-world"


def test_cjk_becomes_hyphen():
    # Intentional failing expectation for the eval.
    assert slugify("你好 世界") == "---"


def test_mixed_ascii_and_cjk():
    assert slugify("Hello 世界") == "hello-"
