import pytest

from apps.core.templatetags.custom_filters import pluralize_ru


@pytest.mark.parametrize(
    "count, expected",
    [
        (0, "слов"),
        (1, "слово"),
        (2, "слова"),
        (4, "слова"),
        (5, "слов"),
        (11, "слов"),
        (14, "слов"),
        (21, "слово"),
        (22, "слова"),
        (25, "слов"),
        (111, "слов"),
    ],
)
def test_pluralize_ru(count, expected):
    assert pluralize_ru(count, "слово,слова,слов") == expected
