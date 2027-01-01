import json

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.achievements.models import Achievement

ACHIEVEMENTS_FILE = settings.BASE_DIR.parent / "achievements.json"


class Command(BaseCommand):
    help = "Create or update achievements from achievements.json."

    def handle(self, *args, **options):
        items = json.loads(ACHIEVEMENTS_FILE.read_text(encoding="utf-8"))
        created_count = 0

        for item in items:
            fields = item["fields"]
            _, created = Achievement.objects.update_or_create(
                code=fields["code"], defaults=fields
            )
            created_count += created

        self.stdout.write(self.style.SUCCESS(f"created: {created_count}"))
