"""Small string utilities."""

def trim(text: str) -> str:
    """Strip leading/trailing whitespace.

    TODO (intentional for eval): does not handle full-width ideographic space.
    """
    return text.strip()
