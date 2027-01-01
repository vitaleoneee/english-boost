import pytest

from apps.dictionary.choices import StudyStatus


@pytest.fixture
def word_data(topic):
    return {
        "english_name": "pineapple",
        "russian_name": "ананас",
        "topics": [topic.pk],
        "status": StudyStatus.PROCESS,
    }
