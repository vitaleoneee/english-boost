from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from .constants import ACHIEVEMENT_TEXTS


class Achievement(models.Model):
    code = models.SlugField(max_length=50, unique=True, verbose_name=_("Code"))
    name = models.CharField(max_length=100, verbose_name=_("Name"))
    description = models.TextField(verbose_name=_("Description"))
    is_secret = models.BooleanField(default=False, verbose_name=_("Secret achievement"))
    icon = models.CharField(
        max_length=50,
        default="bi-award-fill",
        verbose_name=_("Icon"),
        help_text=_("Bootstrap Icons class, for example: bi-book-fill"),
    )

    class Meta:
        verbose_name = _("Achievement")
        verbose_name_plural = _("Achievements")

    def __str__(self):
        return self.name

    @property
    def title(self):
        texts = ACHIEVEMENT_TEXTS.get(self.code)
        return texts[0] if texts else self.name

    @property
    def text(self):
        texts = ACHIEVEMENT_TEXTS.get(self.code)
        return texts[1] if texts else self.description


class UserAchievement(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name=_("User")
    )
    achievement = models.ForeignKey(
        Achievement, on_delete=models.CASCADE, verbose_name=_("Achievement")
    )
    awarded_at = models.DateTimeField(
        auto_now_add=True, verbose_name=_("Award date and time")
    )
    is_seen = models.BooleanField(default=False)

    class Meta:
        verbose_name = _("User achievement")
        verbose_name_plural = _("User achievements")
        ordering = ["user", "achievement"]
        constraints = [
            models.UniqueConstraint(
                fields=("user", "achievement"), name="unique_user_achievement"
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.achievement.name}"
