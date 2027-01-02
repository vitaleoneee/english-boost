import logging
from datetime import timedelta

from django.utils import timezone

from apps.achievements.constants import (
    WORD_ACHIEVEMENTS,
    TIME_ACHIEVEMENTS,
    SRS_ACHIEVEMENTS,
    FLAWLESS_SRS_ACHIEVEMENTS,
)
from apps.achievements.models import Achievement, UserAchievement
from redis_service import r

logger = logging.getLogger(__name__)


def is_night():
    return timezone.localtime().hour < 5


class AchievementChecker:
    def __init__(self, user):
        self.user = user
        self.new_achievements = []

    def _try_grant_achievement(self, code):
        achievement = Achievement.objects.filter(code=code).first()
        if achievement is None:
            # A missing reward must not break the user's action
            logger.warning("Achievement %r is missing in the database", code)
            return

        if not UserAchievement.objects.filter(
            user=self.user, achievement=achievement
        ).exists():
            UserAchievement.objects.create(
                user=self.user, achievement=achievement, is_seen=False
            )
            self.new_achievements.append(code)

    def check_word_count(self):
        words_count = self.user.words.count()

        for threshold, code in WORD_ACHIEVEMENTS:
            if words_count >= threshold:
                self._try_grant_achievement(code)

        return self.new_achievements

    def check_deleted_words(self):
        key = f"{self.user.username}:{self.user.id}:del_counter"
        count = int(r.get(key) or 0)

        if count >= 10:
            self._try_grant_achievement("the-cleaner")

        return self.new_achievements

    def check_day_count(self):
        """Count days in a row. A missed day starts the count again."""
        today = timezone.localdate()
        counter_key = f"{self.user.username}:{self.user.id}:day_counter"
        last_date_key = f"{self.user.username}:{self.user.id}:last_day_check"

        last_date = r.get(last_date_key)
        if last_date == str(today):
            return self.new_achievements

        if last_date == str(today - timedelta(days=1)):
            r.incr(counter_key)
        else:
            r.set(counter_key, 1)
        r.set(last_date_key, str(today))

        day_count = int(r.get(counter_key) or 0)
        for threshold, code in TIME_ACHIEVEMENTS:
            if day_count >= threshold:
                self._try_grant_achievement(code)

        return self.new_achievements

    def check_night_achievement(self):
        if is_night():
            self._try_grant_achievement("night-owl")

        return self.new_achievements

    def check_srs_session_count(self):
        srs_session_count = int(
            r.get(f"{self.user.username}:{self.user.id}:srs_session_counter") or 0
        )
        for threshold, code in SRS_ACHIEVEMENTS:
            if srs_session_count >= threshold:
                self._try_grant_achievement(code)

        return self.new_achievements

    def check_srs_accuracy_counter(self):
        srs_accuracy_counter = int(
            r.get(f"{self.user.username}:{self.user.id}:srs_accuracy_counter") or 0
        )
        for threshold, code in FLAWLESS_SRS_ACHIEVEMENTS:
            if srs_accuracy_counter >= threshold:
                self._try_grant_achievement(code)

        return self.new_achievements
