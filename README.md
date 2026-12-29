# English Boost

English Boost is a Django web application designed to help users learn English. The project offers an interactive and
user-friendly platform with a spaced repetition system (SRS), a personal dictionary, and an achievement system.

## Features

- 📚 Personal dictionary — add words to study and listen to pronunciation.
- 🔁 Spaced repetition (SRS) — words appear in the test at the right time so you don’t forget them.
- 🏆 Achievement system — get rewards for progress and regular practice.
- 🔐 Authentication system — convenient and simple registration and login system.
- 🛠️ Admin panel with Unfold — a modern admin panel.
- 🐳 Fully Docker-ready — easy to run and deploy with Docker Compose.

## Technologies

* Django 6.0
* PostgreSQL
* Redis
* Docker
* django-allauth
* django-unfold

## 👨‍💻 Docker Installation

You need [Docker](https://docs.docker.com/get-started/get-docker/) with Docker Compose. Port 80 must be free.

1. Clone the repository
    ```bash
    git clone https://github.com/vitaleoneee/english-boost.git
    cd english-boost
    ```

2. Create a `.env` file from the example:
    ```bash
    cp .env.example .env
    ```

   Replace these values with your own:

   | Variable | Meaning |
   |---|---|
   | `DB_NAME`, `DB_USER`, `DB_PASSWORD` | database that will be created on the first start |
   | `SECRET_KEY` | any long random string |
   | `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_PASSWORD`, `DJANGO_SUPERUSER_EMAIL` | your admin account |

   Keep `DB_HOST=db` and `REDIS_HOST=redis`. `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` are only needed to send emails (for example, password reset).

3. Build and run the containers:
    ```bash
    docker compose up --build --watch
    ```

On every start the application will automatically:

* Wait until PostgreSQL is ready
* Apply migrations
* Create or update system topics and achievements
* Collect static files
* Create the superuser, if it does not exist
* Start Gunicorn

Then open the site at http://localhost and the admin panel at http://localhost/admin/

🔧 Useful Docker Commands

1. Run in background:
    ```bash
    docker compose up --build -d
    ```

2. Stop:
    ```bash
    docker compose down
    ```

3. View logs:
    ```bash
    docker compose logs -f
    ```

4. Stop and **delete the database**:
    ```bash
    docker compose down -v
    ```

## Below is a detailed guide on how to install the application WITHOUT Docker and NGINX 👇

<details>
<summary>Installation</summary>

You need Python 3.12+, [uv](https://docs.astral.sh/uv/getting-started/installation/), PostgreSQL and Redis.

1. Clone the repository and go to the project folder:
    ```bash
    git clone https://github.com/vitaleoneee/english-boost.git
    cd english-boost
    ```

2. Install dependencies (uv creates the virtual environment itself):
    ```bash
    uv sync
    ```

3. Install and start Redis

   - Windows: download the installer from [here](https://github.com/tporadowski/redis/releases), then run `redis-server`
   - Ubuntu/Debian:
       ```bash
       sudo apt update
       sudo apt install redis-server
       sudo service redis-server start
       ```
   - macOS (Homebrew):
       ```bash
       brew install redis
       brew services start redis
       ```

4. Create the database (PostgreSQL must be running):
    ```bash
    createdb -h 127.0.0.1 -U postgres english-boost
    ```

   On Windows `createdb.exe` is in `C:\Program Files\PostgreSQL\<version>\bin`. You can also create the database in pgAdmin.

5. Create a `.env` file from the example:
    ```bash
    cp .env.example .env
    ```

6. Set these variables in `.env`:
    ```bash
    DEBUG=True
    SECRET_KEY=your-secret-key
    DB_NAME=english-boost
    DB_USER=postgres
    DB_PASSWORD=your-password
    DB_HOST=127.0.0.1
    DB_PORT=5432
    REDIS_HOST=127.0.0.1
    REDIS_PORT=6379
    REDIS_DB=0
    ```

7. Apply migrations and load system topics and achievements:
    ```bash
    uv run python manage.py migrate
    uv run python manage.py sync_topics
    uv run python manage.py sync_achievements
    ```

8. Create a superuser:
    ```bash
    uv run python manage.py createsuperuser
    ```

9. Start the server and open http://127.0.0.1:8000
    ```bash
    uv run python manage.py runserver
    ```

</details>

## 📸 Screenshots

### 🔍 Main page

![First photo - main page](screenshots/main-page1.png)
![Second photo - main page](screenshots/main-page2.png)

### 🧠 Srs system

![SRS system](screenshots/srs-system.png)

### 🏆 Achievements

![Achievements](screenshots/achievements.png)

### ⚙️ Admin Panel

![Admin Panel](screenshots/admin-panel.png)