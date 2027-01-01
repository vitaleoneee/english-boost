from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView

from apps.achievements.models import Achievement, UserAchievement


class AchievementsView(LoginRequiredMixin, TemplateView):
    template_name = "achievements/achievements.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        all_achievements = Achievement.objects.all()
        user_achievements = UserAchievement.objects.filter(
            user=self.request.user
        ).select_related("achievement")

        earned_ids = {ua.achievement_id for ua in user_achievements}

        context["selected"] = "achievements"
        context["user_achievements"] = user_achievements
        context["available_achievements"] = [
            a for a in all_achievements if not a.is_secret and a.id not in earned_ids
        ]
        context["secret_achievements"] = [
            a for a in all_achievements if a.is_secret and a.id not in earned_ids
        ]
        return context


@login_required
@require_POST
def mark_achievements_seen(request):
    UserAchievement.objects.filter(
        user=request.user,
        is_seen=False,
    ).update(is_seen=True)
    return HttpResponse(status=204)
