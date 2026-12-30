import pytest
import redis

from apps.dictionary.models import Topic, Word
from redis_service import REDIS_DB, REDIS_HOST, REDIS_PORT, r

TEST_REDIS_DB = 15


@pytest.fixture(autouse=True)
def clean_redis(monkeypatch):
    """Every test gets an empty Redis database that is not the working one."""
    assert REDIS_DB != TEST_REDIS_DB, "Tests would wipe the working Redis database"

    # Modules import `r` directly, so the pool is replaced inside that object
    pool = redis.ConnectionPool(
        host=REDIS_HOST, port=REDIS_PORT, db=TEST_REDIS_DB, decode_responses=True
    )
    monkeypatch.setattr(r, "connection_pool", pool)

    r.flushdb()
    yield
    r.flushdb()
    pool.disconnect()


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user(username="learner", password="pass")


@pytest.fixture
def logged_in(client, user):
    client.force_login(user)
    return client


@pytest.fixture
def topic(db):
    return Topic.objects.create(code="test-topic", name="Test topic")


@pytest.fixture
def word(user):
    return Word.objects.create(user=user, english_name="apple", russian_name="яблоко")
