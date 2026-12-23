# Vehicles-API

REST API (Django REST Framework) for owners, their vehicles (`/Owners/`, `/Vehicles/`) and vehicle specifications (`/Specifications/`), taken from the [RDW open data](https://opendata.rdw.nl/). API docs at `/swagger-ui/`; no authentication.

[![CI](https://github.com/Miguel-Pinto99/vehicles-api/actions/workflows/ci.yml/badge.svg)](https://github.com/Miguel-Pinto99/vehicles-api/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Miguel-Pinto99/vehicles-api/actions/workflows/codeql.yml/badge.svg)](https://github.com/Miguel-Pinto99/vehicles-api/actions/workflows/codeql.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-blue?style=flat&logo=python&logoColor=white)
![Django 5.2](https://img.shields.io/badge/Django-5.2-092E20?style=flat&logo=django)
[![uv](https://img.shields.io/badge/packages-uv-DE5FE9?style=flat&logo=uv&logoColor=white)](https://docs.astral.sh/uv/)
[![Built with Cookiecutter Django](https://img.shields.io/badge/built%20with-Cookiecutter%20Django-ff69b4.svg?logo=cookiecutter)](https://github.com/cookiecutter/cookiecutter-django/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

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

    git clone https://github.com/Miguel-Pinto99/vehicles-api.git
    cd vehicles-api
    docker compose -f docker-compose.local.yml up --build

The API is at `http://localhost:8000` and the API docs at `http://localhost:8000/swagger-ui/`. Keep this terminal open and, in a second one, prefix the commands below with `docker compose -f docker-compose.local.yml run --rm django`.

### Setting Up Your Users

- To create a **normal user account**, just go to Sign Up and fill out the form. Once you submit it, you'll see a "Verify Your E-mail Address" page. Open Mailpit at `http://127.0.0.1:8025` to read the verification message, and open the link in it. Now the user's email should be verified and ready to go.

- To create a **superuser account**, use this command:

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

Please note: For Celery's import magic to work, it is important _where_ the celery commands are run. If you are in the same folder with _manage.py_, you should be right.

To run [periodic tasks](https://docs.celeryq.dev/en/stable/userguide/periodic-tasks.html), you'll need to start the celery beat scheduler service. You can start it as a standalone process:

```bash
celery -A config.celery_app beat
```

### Email Server

In development, it is often nice to be able to see emails that are being sent from your application. For that reason local SMTP server [Mailpit](https://github.com/axllent/mailpit) with a web interface is available as docker container.

It starts with the other containers; read the sent messages at `http://127.0.0.1:8025`.

### Sentry

Sentry is an error logging aggregator service. You can sign up for a free account at <https://sentry.io/signup/> or download and host it yourself.
The system is set up with reasonable defaults, including 404 logging and integration with the WSGI application.

Set `SENTRY_DSN` in production to enable it; leave it empty to turn it off.

## Deployment

The following details how to deploy this application.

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
| publish | `main` and `v*` tags, after the jobs above | pushes `ghcr.io/miguel-pinto99/vehicles-api` |
| release | `v*` tags | creates a GitHub release with generated notes |

CodeQL also runs on pull requests, `main` and weekly.
