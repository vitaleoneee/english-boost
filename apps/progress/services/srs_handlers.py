from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from apps.progress.constants import (
    SRS_CORRECT_ANSWER_MSG,
    SRS_LEARNED_MSG,
    SRS_WORD_NOT_AVAILABLE_MSG,
    SRS_WRONG_ANSWER_MSG,
)
from apps.progress.forms import WordCheckForm
from apps.achievements.checker import AchievementChecker
from apps.progress.models import UserSRS
from redis_service import r


def redirect_to_srs_page(request):
    if request.htmx:
        return None

    page = request.POST.get("page", "")
    url = reverse("progress:srs_technique")
    return redirect(f"{url}?page={page}" if page.isdigit() and int(page) > 0 else url)


def handle_srs_post(request):
    """
    Handling a POST request to check a word in SRS
    """
    word_id = request.POST.get("check_word")

    srs = get_object_or_404(
        UserSRS.objects.select_related("word"),
        word_id=word_id,
        user=request.user,
    )
    word = srs.word

    if not srs.is_due:
        messages.error(request, SRS_WORD_NOT_AVAILABLE_MSG)
        return redirect_to_srs_page(request)

    form = WordCheckForm(request.POST, prefix=f"word_{word.id}")
    if not form.is_valid():
        messages.error(request, _("Incorrect form"))
        return redirect_to_srs_page(request)

    user_input = form.cleaned_data["translate_input"].strip().lower()
    is_correct = user_input == word.russian_name.strip().lower()

    if is_correct:
        r.incr(f"{request.user.username}:{request.user.id}:srs_session_counter")
        r.incr(f"{request.user.username}:{request.user.id}:srs_accuracy_counter")
    else:
        r.set(f"{request.user.username}:{request.user.id}:srs_accuracy_counter", 0)

    learned = srs.update_after_answer(correct=is_correct)

    if is_correct:
        checker = AchievementChecker(request.user)
        checker.check_srs_session_count()
        checker.check_srs_accuracy_counter()

    if learned:
        messages.success(request, SRS_LEARNED_MSG.format(word.english_name))
    elif is_correct:
        messages.success(request, SRS_CORRECT_ANSWER_MSG)
    else:
        messages.error(
            request,
            SRS_WRONG_ANSWER_MSG.format(
                word=word.english_name,
                translation=word.russian_name,
                answer=form.cleaned_data["translate_input"],
            ),
        )
    return redirect_to_srs_page(request)
