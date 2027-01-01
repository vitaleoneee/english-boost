from io import StringIO

import pytest
from django.core.management import CommandError, call_command

from apps.dictionary.models import Topic, Word
from apps.dictionary.topic_catalog import SYSTEM_TOPICS

pytestmark = pytest.mark.django_db

CATALOG_CODES = {item["code"] for item in SYSTEM_TOPICS}


def sync_topics(*args):
    output = StringIO()
    call_command("sync_topics", *args, stdout=output)
    return output.getvalue()


@pytest.fixture
def obsolete_topic():
    """A system topic that is no longer in the catalog."""
    return Topic.objects.create(code="obsolete", name="Obsolete", is_system=True)


@pytest.fixture
def linked_word(user, obsolete_topic):
    word = Word.objects.create(user=user, english_name="apple", russian_name="яблоко")
    word.topics.add(obsolete_topic)
    return word


def test_creates_catalog_topics_once():
    sync_topics()
    output = sync_topics()

    codes = set(Topic.objects.filter(is_system=True).values_list("code", flat=True))
    assert codes == CATALOG_CODES
    assert f"unchanged: {len(CATALOG_CODES)}" in output


def test_restores_changed_and_inactive_topic():
    data = SYSTEM_TOPICS[0]
    Topic.objects.create(code=data["code"], name="Wrong name", is_active=False)

    sync_topics()

    topic = Topic.objects.get(code=data["code"])
    assert topic.name == data["name"]
    assert topic.description == data["description"]
    assert topic.is_active


def test_archives_obsolete_topic(obsolete_topic, linked_word):
    sync_topics()

    obsolete_topic.refresh_from_db()
    assert not obsolete_topic.is_active
    assert list(linked_word.topics.all()) == [obsolete_topic]


def test_keeps_non_system_topic(topic):
    topic.is_system = False
    topic.save()

    sync_topics("--delete-obsolete", "--force")

    topic.refresh_from_db()
    assert topic.is_active


def test_dry_run_changes_nothing(obsolete_topic):
    output = sync_topics("--dry-run", "--delete-obsolete")

    assert output.strip().splitlines()[-1].startswith("Dry run: ")
    assert list(Topic.objects.all()) == [obsolete_topic]
    assert Topic.objects.get().is_active


def test_deletes_unused_obsolete_topic(obsolete_topic):
    sync_topics("--delete-obsolete")

    assert not Topic.objects.filter(code="obsolete").exists()


def test_does_not_delete_used_topic_without_force(obsolete_topic, linked_word):
    sync_topics("--delete-obsolete")

    assert Topic.objects.filter(code="obsolete").exists()


def test_force_deletes_used_topic_but_keeps_word(obsolete_topic, linked_word):
    sync_topics("--delete-obsolete", "--force")

    assert not Topic.objects.filter(code="obsolete").exists()
    assert Word.objects.filter(pk=linked_word.pk).exists()


def test_force_requires_delete_obsolete():
    with pytest.raises(CommandError):
        sync_topics("--force")
