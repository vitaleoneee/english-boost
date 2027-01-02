import pytest
from django.core.exceptions import ValidationError
from django.utils import translation

from apps.core.validators import CustomMinimumLengthValidator

validator = CustomMinimumLengthValidator(min_length=8)


def test_short_password_is_rejected():
    with pytest.raises(ValidationError) as error:
        validator.validate("a" * 7)

    assert error.value.code == "password_too_short"
    assert error.value.params == {"min_length": 8}


def test_password_of_minimum_length_is_accepted():
    validator.validate("a" * 8)


def test_help_text_contains_minimum_length():
    with translation.override("en"):
        assert "at least 8 characters" in validator.get_help_text()
