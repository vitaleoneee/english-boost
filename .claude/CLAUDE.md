# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

English Boost: a Django app for learning English vocabulary (personal dictionary, spaced repetition, achievements). Server-rendered templates with HTMX and Bootstrap, PostgreSQL, Redis, django-allauth, django-unfold admin. Python 3.12+, dependencies managed with uv. `pyproject.toml` is the source of truth for versions.

## Commands

Local run (needs PostgreSQL and Redis running, `.env` copied from `.env.example` with `DB_HOST` and `REDIS_HOST` set to `127.0.0.1` and `DEBUG=True`):

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py sync_topics          # --dry-run shows planned changes
uv run python manage.py sync_achievements
uv run python manage.py runserver
```

Docker (web, db, redis, nginx on port 80; `entrypoint.sh` runs migrate, both syncs, collectstatic and creates the superuser):

```bash
docker compose up --build --watch
docker compose exec web python manage.py <command>
```

Lint and format (ruff is in the `dev` extra; pre-commit runs `ruff-format` and `ruff` with the version pinned in `.pre-commit-config.yaml`):

```bash
uv run --extra dev ruff check .
uv run --extra dev ruff format .
uv run pre-commit run --all-files
```

Translations (languages: en, ru, uk). Both `.po` and compiled `.mo` files are committed and the Docker build does not compile them, so recompile after editing. Requires GNU gettext.

```bash
uv run python manage.py makemessages -l ru -l uk --ignore=.venv
uv run python manage.py compilemessages --ignore=.venv
```

Tests (pytest + pytest-django; need PostgreSQL and Redis running):

```bash
uv run --extra dev pytest
uv run --extra dev pytest apps/dictionary/tests/views/test_add_word.py::test_learned_word_is_saved_without_srs
```

Tests live in `apps/<app>/tests/`, in the app that owns the code performing the action (creating the SRS row on word add is a `dictionary` test). Shared fixtures are in the root `conftest.py`, app-specific ones in `apps/<app>/tests/conftest.py`. Its autouse fixture points `redis_service.r` at Redis database 15 and flushes it around every test. The `dictionary` app (models, form, views, `sync_topics`) and the `achievements` app (models, checker, middleware, context processor, views, `sync_achievements`) are covered, as is `core` (views, form, password validator, template filter); `progress` has only one SRS answer test and is due for a rework (issue #15).

## Architecture

Settings are the `config.settings.base` module (`manage.py`, `wsgi.py`); Unfold admin config is in `config/settings/unfold.py`. Because `BASE_DIR` is the `config/` directory, repo-root paths are written as `BASE_DIR.parent / ...`.

Four apps under `apps/`:

- `core`: landing page, contact form, toast endpoint, custom password validator.
- `dictionary`: `Word` (owned by a user) and `Topic`; adding, filtering and deleting words.
- `progress`: SRS review.
- `achievements`: achievement models, grant checks, daily-check middleware, page and toast context processor.

Allauth views are wired one by one in `config/urls.py` (`allauth.urls` is not included), with templates in the root `templates/account/`.

### Word lifecycle

`NewDictionaryWordView` saves the word, its topics and, if the status is `PROCESS`, a `UserSRS` row in one transaction. The SRS row is created by the view, not by the model. `UserSRS.update_after_answer` implements SM-2; once the interval reaches `SRS_LEARNED_THRESHOLD` (`progress/constants.py`), the word becomes `LEARNED` and its `UserSRS` row is deleted. Answer checking is in `progress/services/srs_handlers.py`.

### HTMX

The SRS and dictionary views return partials for HTMX requests. They fire `srsReviewed` / `wordDeleted`, which make the page reload the toasts from `core:toasts`. Unseen achievements reach templates through the `apps.achievements.context_processors.unseen_achievements` context processor.

### Redis

The client is `r` in the root `redis_service.py`. It holds per-user counters that are not in the database (deleted words, study days, SRS answers, correct streak), with keys shaped `{username}:{user_id}:<name>`. `DailyCheckMiddleware` reads Redis on every authenticated request, so logged-in pages fail without it.

### Achievements and topics are code-managed data

- An achievement is defined in three places linked by `code`: `achievements.json` (the DB row, loaded by `sync_achievements`), `ACHIEVEMENT_TEXTS` in `achievements/constants.py` (translatable title and text) and a grant rule in `achievements/checker.py` (most thresholds are lists in `constants.py`).
- Grant checks are called from the `Word` AFTER_CREATE hook, the SRS handler, `delete_selected_words` (a bulk delete, so no model hook fires) and `DailyCheckMiddleware`.
- System topics live in `dictionary/topic_catalog.py` and are loaded by `sync_topics`, which deactivates topics removed from the catalog. Names are wrapped in `gettext_noop` and translated at display time.
