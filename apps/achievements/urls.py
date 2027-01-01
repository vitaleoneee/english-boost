from django.urls import path

from apps.achievements.views import AchievementsView, mark_achievements_seen

app_name = "achievements"

urlpatterns = [
    path("", AchievementsView.as_view(), name="list"),
    path("seen/", mark_achievements_seen, name="mark-seen"),
]
