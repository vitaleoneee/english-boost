import json
from io import StringIO

import pytest
from django.core.management import call_command

from apps.achievements.constants import ACHIEVEMENT_TEXTS
from apps.achievements.management.commands.sync_achievements import ACHIEVEMENTS_FILE
from apps.achievements.models import Achievement

pytestmark = pytest.mark.django_db

ITEMS = json.loads(ACHIEVEMENTS_FILE.read_text(encoding="utf-8"))
FILE_CODES = {item["fields"]["code"] for item in ITEMS}


def sync_achievements():
    output = StringIO()
    call_command("sync_achievements", stdout=output)
    return output.getvalue()


def test_creates_achievements_from_file():
    output = sync_achievements()

    codes = set(Achievement.objects.values_list("code", flat=True))
    assert codes == FILE_CODES
    assert f"created: {len(FILE_CODES)}" in output


def test_second_run_creates_nothing():
    sync_achievements()
    output = sync_achievements()

    assert Achievement.objects.count() == len(FILE_CODES)
    assert "created: 0" in output


def test_restores_changed_achievement():
    data = ITEMS[0]["fields"]
    Achievement.objects.create(code=data["code"], name="Wrong name", description="-")

    sync_achievements()

    achievement = Achievement.objects.get(code=data["code"])
    assert achievement.name == data["name"]
    assert achievement.description == data["description"]
    assert achievement.icon == data["icon"]


def test_keeps_achievement_missing_from_file():
    Achievement.objects.create(code="old", name="Old", description="-")

    sync_achievements()

    assert Achievement.objects.filter(code="old").exists()


def test_file_and_constants_have_the_same_codes():
    assert FILE_CODES == set(ACHIEVEMENT_TEXTS)
