from django.db import migrations


ACHIEVEMENT_CODES = {
    "Начинающий": "beginner",
    "Первый десяток": "first-ten",
    "Словарный строитель": "vocabulary-builder",
    "Лексический мастер": "vocabulary-master",
    "Тысяча слов": "one-thousand-words",
    "Первый день": "first-day",
    "Ученик дисциплины": "disciplined-learner",
    "Ты как часы": "like-clockwork",
    "Ночной совёнок": "night-owl",
    "Первое повторение": "first-review",
    "Сила повторения": "power-of-repetition",
    "Чемпион памяти": "memory-champion",
    "Железная концентрация": "iron-focus",
    "Безупречная сессия": "perfect-session",
    "Очиститель": "the-cleaner",
}


def set_achievement_codes(apps, schema_editor):
    Achievement = apps.get_model("progress", "Achievement")
    used = set()
    for achievement in Achievement.objects.order_by("pk"):
        code = ACHIEVEMENT_CODES.get(achievement.name)
        # Unknown names and duplicates still need a unique value
        if code is None or code in used:
            code = f"achievement-{achievement.pk}"
        used.add(code)
        achievement.code = code
        achievement.save(update_fields=["code"])


class Migration(migrations.Migration):
    dependencies = [("progress", "0020_achievement_code")]

    operations = [
        migrations.RunPython(set_achievement_codes, migrations.RunPython.noop),
    ]
