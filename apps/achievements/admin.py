from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.achievements.models import Achievement, UserAchievement


@admin.register(Achievement)
class AchievementAdmin(ModelAdmin):
    search_fields = ("code", "name", "description")
    list_filter = ("is_secret",)
    compressed_fields = True
    warn_unsaved_form = True
    list_display = ("id", "code", "name", "icon", "is_secret", "description")


@admin.register(UserAchievement)
class UserAchievementAdmin(ModelAdmin):
    search_fields = ("user__username", "achievement__name")
    list_filter = ("achievement",)
    compressed_fields = True
    warn_unsaved_form = True
    list_display = ("user", "achievement", "awarded_at")
