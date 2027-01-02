from unittest.mock import MagicMock, patch

import pytest
from django.urls import reverse
from django.utils import translation

from apps.achievements.models import Achievement, UserAchievement

INDEX_URL = reverse("core:index")
TOASTS_URL = reverse("core:toasts")
SEND_URL = reverse("core:send-features")

FORM_DATA = {
    "full_name": "Ivan Petrov",
    "email": "ivan@example.com",
    "message": "Add dark theme",
}


def shown_message(response):
    """The text on the button that replaces the form's submit button."""
    with translation.override("en"):
        return str(response.context["message"])


def test_feedback_is_sent_by_email(logged_in, mailoutbox, settings):
    settings.EMAIL_HOST_USER = "owner@example.com"

    response = logged_in.post(SEND_URL, FORM_DATA)

    assert shown_message(response) == "Form sent successfully!"
    assert len(mailoutbox) == 1
    mail = mailoutbox[0]
    assert mail.to == ["owner@example.com"]
    assert mail.subject == "Message from Ivan Petrov (ivan@example.com)!"
    assert mail.body == "Add dark theme"


@pytest.mark.parametrize("name", ["Petrov, Ivan", "Ivan <Admin>", "a@b"])
def test_name_does_not_change_mail_addresses(logged_in, mailoutbox, settings, name):
    settings.EMAIL_HOST_USER = "owner@example.com"

    logged_in.post(SEND_URL, {**FORM_DATA, "full_name": name})

    message = mailoutbox[0].message()
    assert message["From"] == "owner@example.com"
    assert message["Reply-To"] == "ivan@example.com"


def test_invalid_feedback_is_not_sent(logged_in, mailoutbox):
    response = logged_in.post(SEND_URL, {**FORM_DATA, "email": "not-an-email"})

    assert shown_message(response).startswith("Form cannot be sent")
    assert mailoutbox == []


@patch("apps.core.views.EmailMessage.send", side_effect=OSError)
def test_mail_error_does_not_break_the_page(send: MagicMock, logged_in):
    response = logged_in.post(SEND_URL, FORM_DATA)

    assert response.status_code == 200
    assert shown_message(response).startswith("Form cannot be sent")
    send.assert_called_once()


@pytest.mark.django_db
def test_guest_cannot_send_feedback(client, mailoutbox):
    response = client.post(SEND_URL, FORM_DATA)

    assert response.status_code == 302
    assert response.url.startswith(reverse("account_login"))
    assert mailoutbox == []


def test_feedback_requires_post(logged_in):
    assert logged_in.get(SEND_URL).status_code == 405


@pytest.mark.django_db
def test_guest_does_not_see_feedback_form(client):
    response = client.get(INDEX_URL)

    assert response.status_code == 200
    assert SEND_URL not in response.content.decode()


def test_logged_in_user_sees_feedback_form(logged_in):
    response = logged_in.get(INDEX_URL)

    assert SEND_URL in response.content.decode()


def test_toasts_show_unseen_achievement(logged_in, user):
    achievement = Achievement.objects.create(
        code="unknown", name="My achievement", description="-"
    )
    UserAchievement.objects.create(user=user, achievement=achievement)

    content = logged_in.get(TOASTS_URL).content.decode()

    assert "My achievement" in content
    assert reverse("achievements:mark-seen") in content


def test_toasts_show_message_of_previous_request(logged_in):
    # Deleting with nothing selected leaves an error message
    logged_in.post(
        reverse("dictionary:delete-selected-words"), headers={"HX-Request": "true"}
    )

    response = logged_in.get(TOASTS_URL)

    (message,) = response.context["messages"]
    assert str(message) in response.content.decode()
