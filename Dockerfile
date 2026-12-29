FROM python:3.13-slim-bookworm

WORKDIR /usr/src/english-boost

COPY --from=ghcr.io/astral-sh/uv:0.12.8 /uv /bin/uv

# The virtual environment lives outside the project folder, so synced files never overwrite it
ENV PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml uv.lock ./

RUN uv sync --locked --no-dev --no-install-project --no-cache

COPY . .

RUN sed -i 's/\r$//g' /usr/src/english-boost/entrypoint.sh
RUN chmod +x /usr/src/english-boost/entrypoint.sh

ENTRYPOINT ["./entrypoint.sh"]

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "config.wsgi:application"]
