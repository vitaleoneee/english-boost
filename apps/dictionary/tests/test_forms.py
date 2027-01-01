from apps.dictionary.forms import NewDictionaryWordForm
from apps.dictionary.models import Topic


def test_active_topic_is_accepted(word_data):
    form = NewDictionaryWordForm(data=word_data)

    assert form.is_valid()


def test_inactive_topic_is_rejected(word_data):
    inactive = Topic.objects.create(code="old", name="Old", is_active=False)
    word_data["topics"] = [inactive.pk]

    form = NewDictionaryWordForm(data=word_data)

    assert not form.is_valid()
    # Only the topic is wrong, every other field is filled in correctly
    assert list(form.errors) == ["topics"]
