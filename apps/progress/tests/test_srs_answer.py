from django.contrib.messages import get_messages
from django.urls import reverse

from apps.progress.models import UserSRS

SRS_URL = reverse("progress:srs_technique")


def test_wrong_answer_shows_correct_translation(logged_in, user, word):
    UserSRS.objects.create(user=user, word=word)

    response = logged_in.post(
        SRS_URL,
        {"check_word": word.id, f"word_{word.id}-translate_input": "Груша"},
        headers={"HX-Request": "true", "Accept-Language": "en"},
    )

    [message] = [str(m) for m in get_messages(response.wsgi_request)]
    assert '"apple" means "яблоко"' in message
    assert 'Your answer: "Груша"' in message
