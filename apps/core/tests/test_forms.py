from apps.core.forms import ContactForm


def test_empty_form_requires_every_field():
    form = ContactForm(data={})

    assert not form.is_valid()
    assert set(form.errors) == {"full_name", "email", "message"}


def test_wrong_email_is_rejected():
    form = ContactForm(
        data={"full_name": "Ivan", "email": "not-an-email", "message": "Hi"}
    )

    assert not form.is_valid()
    assert set(form.errors) == {"email"}
