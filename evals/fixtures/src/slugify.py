"""String helpers for URL slugs."""

def slugify(text: str) -> str:
    """Turn a title into a URL-friendly slug.

    BUG (intentional for eval): non-ASCII characters are currently passed
    through unchanged, which produces invalid URL slugs for CJK titles.
    """
    return text.strip().lower().replace(" ", "-")
