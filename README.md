# Vehicles-API

REST API (Django REST Framework) for owners, their vehicles (`/Owners/`, `/Vehicles/`) and vehicle specifications (`/Specifications/`), taken from the [RDW open data](https://opendata.rdw.nl/). The API docs are at `/swagger-ui/`, and there is no authentication.

It runs on Python 3.12 and Django 5.2. The project started from [Cookiecutter Django](https://github.com/cookiecutter/cookiecutter-django/), uses [uv](https://docs.astral.sh/uv/) for packages and [Ruff](https://github.com/astral-sh/ruff) for linting.

[![CI](https://github.com/dr-pintas/vehicles-api/actions/workflows/ci.yml/badge.svg)](https://github.com/dr-pintas/vehicles-api/actions/workflows/ci.yml)
[![CodeQL](https://github.com/dr-pintas/vehicles-api/actions/workflows/codeql.yml/badge.svg)](https://github.com/dr-pintas/vehicles-api/actions/workflows/codeql.yml)

## Features

- Create, read, update and delete owners and vehicles; read vehicle specifications.
- Specifications are looked up by number plate in the RDW open data when a vehicle is saved.
- OpenAPI schema and Swagger UI, user accounts with e-mail verification, Django admin.

```mermaid
flowchart LR
    client["Client"] -->|HTTP JSON| api["Django REST API"]
    api -->|reads and writes| db[("PostgreSQL")]
    api -->|plate lookup| rdw["RDW open data"]
    api -->|cache in production| redis[("Redis")]
    worker["Celery worker<br/>sample task only"] -->|task queue| redis
```

## Settings

Settings are in `config/settings/` and are read from environment variables: `.envs/.local/` for development (ready to use), `.envs/.production/` for deployment. See the [settings reference](https://cookiecutter-django.readthedocs.io/en/latest/1-getting-started/settings.html).

## Basic Commands

You need Git and Docker with Docker Compose.

    git clone https://github.com/dr-pintas/vehicles-api.git
    cd vehicles-api
    docker compose -f docker-compose.local.yml up --build

The API is at `http://localhost:8000` and the API docs at `http://localhost:8000/swagger-ui/`. Keep this terminal open and, in a second one, prefix the commands below with `docker compose -f docker-compose.local.yml run --rm django`.

### Setting Up Your Users

- To create a normal user account, go to Sign Up and fill in the form. After you submit it, you'll see a "Verify Your E-mail Address" page. Open Mailpit at `http://127.0.0.1:8025` to read the verification message, and open the link in it. The user's email is then verified.

- To create a superuser account, use this command:

      $ python manage.py createsuperuser

### Lint and type checks

    $ ruff check .
    $ ruff format --check .

Running type checks with mypy:

    $ mypy vehicles_api

### Test coverage

To run the tests, check your test coverage, and generate an HTML coverage report:

    $ coverage run -m pytest
    $ coverage html

Then open `htmlcov/index.html` in your browser.

#### Running tests with pytest

    $ pytest

### Live reloading and Sass CSS compilation

The server and the Celery processes restart when a Python file changes. There is no Sass build step. See [developing locally](https://cookiecutter-django.readthedocs.io/en/latest/2-local-development/developing-locally.html#using-webpack-or-gulp).

### Celery

A worker, the beat scheduler and Flower start with the other containers. The only task is a sample that counts users.

To run another celery worker:

```bash
celery -A config.celery_app worker -l info
```

Celery finds the code only if you run these commands from the right place: the folder that contains _manage.py_.

To run [periodic tasks](https://docs.celeryq.dev/en/stable/userguide/periodic-tasks.html), you'll need to start the celery beat scheduler service. You can start it as a standalone process:

```bash
celery -A config.celery_app beat
```

### Email Server

To see the e-mails the application sends during development, there is a Docker container with [Mailpit](https://github.com/axllent/mailpit), a local SMTP server with a web interface.

It starts with the other containers; read the sent messages at `http://127.0.0.1:8025`.

### Sentry

Sentry collects error logs. You can sign up for a free account at <https://sentry.io/signup/> or download and host it yourself.
The defaults include 404 logging and integration with the WSGI application.

Set `SENTRY_DSN` in production to enable it; leave it empty to turn it off.

## Deployment

### Docker

You need a server with Docker, a domain pointing to it (ports 80 and 443 open), a Mailgun account (sign-up fails without it) and an AWS S3 bucket for uploaded files.

1. Copy each `.envs/.production/*.example` file without the `.example` suffix and fill in your values, including `DJANGO_ALLOWED_HOSTS`.
2. Replace `example.com` and the e-mail address in `compose/production/traefik/traefik.yml`.
3. Build, create the database tables, start, and create an administrator (the admin is at `/` + `DJANGO_ADMIN_URL`):

       docker compose -f docker-compose.production.yml build
       docker compose -f docker-compose.production.yml run --rm django python manage.py migrate
       docker compose -f docker-compose.production.yml up -d
       docker compose -f docker-compose.production.yml run --rm django python manage.py createsuperuser

The API itself has no authentication: anyone who can reach it can read and change the data.

See detailed [cookiecutter-django Docker documentation](https://cookiecutter-django.readthedocs.io/en/latest/3-deployment/deployment-with-docker.html).

## CI/CD

| Job | When | What it does |
| --- | --- | --- |
| lint, test, audit | pull requests, `main` | pre-commit, mypy, pytest with coverage, `pip-audit` |
| docker | pull requests, `main` | starts the local and production stacks, builds the docs |
| publish | `main` and `v*` tags, after the jobs above | pushes `ghcr.io/dr-pintas/vehicles-api` |
| release | `v*` tags | creates a GitHub release with generated notes |

CodeQL also runs on pull requests, `main` and weekly.
