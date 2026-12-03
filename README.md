# proof-of-work

An open-source, self-hostable platform for tracking, visualizing, and discovering contributions across developer communities.

The long-term goal is a dashboard that brings GitHub contribution activity into a community context: helping developers see their work over time and helping community organizers understand participation across their members and projects.

## Current status

This project is in early development. The repository currently provides:

- A Flask backend with a health endpoint at `GET /api/health`.
- SQLAlchemy models for contributors, communities, and community memberships.
- An initial Alembic migration for creating the database schema.
- SQLite storage, Docker Compose configuration, and backend tests.

The dashboard UI, GitHub data collection, authentication, and APIs for managing communities or contributors are planned. There is no end-user dashboard to sign into yet, and no GitHub token is required by the current code.

## Run with Docker (users and self-hosters)

Install Docker with Docker Compose support. From a local checkout of this repository, run these commands in the repository root:

```sh
docker compose build
docker compose run --rm backend python -m alembic upgrade head
docker compose up -d
```

Migrations are a separate step; starting the container does not apply them automatically. The migration command and running backend use the same persistent database volume.

Open [http://localhost:5000/api/health](http://localhost:5000/api/health). A successful response is HTTP 200 with:

```json
{"status": "healthy"}
```

This endpoint checks that the Flask application responds; it does not check database connectivity or migration status. The root URL (`/`) currently returns 404 because a dashboard has not been implemented.

Useful commands, also run from the repository root:

```sh
# View application logs.
docker compose logs -f backend

# Check the database migration revision.
docker compose exec backend python -m alembic current

# Stop and remove containers while retaining database data.
docker compose down
```

After updating your checkout, repeat the build, migration, and startup commands. The Compose setup binds the service to `127.0.0.1:5000` and stores SQLite data in the named volume `dashboard_data`, mounted at `/data` inside the container. `docker compose down` preserves this volume; adding `--volumes` removes it and its database.

## Local development

Use Python 3.12, matching the Docker image and the Python version recorded in the compiled dependency files. Start in the repository root.

### Windows (PowerShell)

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m alembic upgrade head
python -m flask --app app.main:create_app run --debug --host 127.0.0.1 --port 5000
```

If PowerShell prevents activation, use `.\.venv\Scripts\python.exe` in place of `python` in each command after creating the virtual environment. Activation is optional when calling that interpreter directly.

### macOS / Linux

```sh
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m alembic upgrade head
python -m flask --app app.main:create_app run --debug --host 127.0.0.1 --port 5000
```

Keep the server running and visit [http://localhost:5000/api/health](http://localhost:5000/api/health). Stop it with `Ctrl+C`. The Flask debug server is for local development; the Docker image runs Gunicorn.

Run the remaining local commands below from `backend/` with the virtual environment active. To install only runtime dependencies, use `python -m pip install -r requirements.txt` instead of the development requirements.

## Configuration

Database settings are read by the database helper and Alembic migration environment. The Flask health endpoint currently operates independently of the database.

| Setting | Local default | Docker Compose value |
| --- | --- | --- |
| `DATABASE_URL` | SQLite file at `backend/data/proof-of-work.db` | `sqlite:////data/proof-of-work.db` |
| HTTP address | Set by the Flask command above: `127.0.0.1:5000` | Host `127.0.0.1:5000`, forwarded to container port `5000` |

Without `DATABASE_URL`, the local database path is resolved from the backend source location, and its parent directory is created automatically. For a custom SQLite URL, create the parent directory yourself first. Relative SQLite paths are relative to the command's working directory.

To select a different local database, set `DATABASE_URL` before running migrations and starting the application. For example, from `backend/`:

PowerShell:

```powershell
New-Item -ItemType Directory -Force data | Out-Null
$env:DATABASE_URL = "sqlite:///data/development.db"
python -m alembic upgrade head
```

macOS / Linux:

```sh
mkdir -p data
export DATABASE_URL="sqlite:///data/development.db"
python -m alembic upgrade head
```

The root `.env.example` is currently empty. The application and migration code do not explicitly load a `.env` file, so set `DATABASE_URL` in your shell for local development. The Compose file sets its own fixed `DATABASE_URL`; change `compose.yaml` or supply a Compose override to use another value in Docker. Setting a host variable or adding it to a root `.env` file alone does not override that fixed container setting.

SQLite is the configured and tested database. Other SQLAlchemy database URLs would require the appropriate driver and verification of migrations against that database.

## Database and migrations

The current schema contains:

| Table | Purpose |
| --- | --- |
| `contributors` | GitHub user ID, username, optional avatar URL, and active status. GitHub IDs are unique. |
| `communities` | Unique community name and optional start and end dates. |
| `community_memberships` | Many-to-many links between contributors and communities, with a composite primary key preventing duplicate memberships. |

SQLite connections enable foreign keys, a five-second busy timeout, and write-ahead logging. Membership foreign keys cascade deletions when a contributor or community is deleted.

From `backend/`, apply migrations and inspect the current revision:

```sh
python -m alembic upgrade head
python -m alembic current
```

After changing a model, generate a migration and review its upgrade and downgrade operations before applying it:

```sh
python -m alembic revision --autogenerate -m "Describe the schema change"
python -m alembic upgrade head
```

Import new model modules in `app/models/__init__.py` so Alembic can discover their metadata. Database selection comes from `DATABASE_URL` or the default path in `app/database.py`; the placeholder `sqlalchemy.url` in `alembic.ini` is not used by the current migration environment.

## Tests and dependency changes

Run the backend test suite from `backend/`:

```sh
python -m pytest
```

The tests cover the health endpoint, SQLite connectivity and connection settings, contributor uniqueness, and community membership relationships. Database tests use temporary SQLite files rather than the development database.

Runtime dependencies are declared in `requirements.in`; development dependencies are declared in `requirements-dev.in`. Their corresponding `.txt` files contain pinned dependencies generated with `pip-compile`. When changing dependencies, update the `.in` files and regenerate the `.txt` files using `pip-tools` under Python 3.12. Regenerate runtime requirements before development requirements, which constrain runtime versions to `requirements.txt`.

## Project layout

```text
proof-of-work/
├── README.md
├── compose.yaml                 # Backend service and persistent SQLite volume
├── .env.example                # Empty placeholder for future configuration
└── backend/
    ├── Dockerfile              # Python 3.12 backend served with Gunicorn
    ├── requirements*.in        # Dependency declarations
    ├── requirements*.txt       # Compiled dependency pins
    ├── alembic.ini
    ├── migrations/             # Alembic environment and schema revisions
    ├── app/
    │   ├── main.py             # Flask application factory and health route
    │   ├── database.py         # Engine, session factory, and declarative base
    │   └── models/             # Contributors, communities, and memberships
    └── tests/                  # Backend tests
```

## Long-term direction

The intended experience is a self-hostable dashboard where organizers define developer communities, connect their members' GitHub identities, and explore contributions over time. Developers should be able to discover community work and understand their own participation across multiple communities.

Proposed milestones:

1. **Manage communities and contributors.** Add APIs and a UI for creating communities and maintaining memberships on top of the existing schema.
2. **Collect GitHub activity.** Add configurable GitHub access and repeatable synchronization, with contribution records for activity such as commits, pull requests, reviews, and issues. Define collection scope, rate-limit handling, and deduplication as part of this work.
3. **Build the dashboard.** Show community summaries, contributor profiles, activity timelines, and filters by community, contributor, repository, and date range.
4. **Support ongoing self-hosted use.** Add synchronization status, useful setup flows, and access controls where needed, along with backup and deployment guidance.

These milestones describe planned work, not features available in the current checkout. GitHub permissions, synchronization settings, and dashboard configuration will be documented as those features are implemented.

## Contributing

Set up the backend, run the tests, and keep changes focused. Include migrations with schema changes, update dependency pins with dependency changes, and document new configuration or user-facing behavior in this README.

## License

This project is available under the [MIT License](LICENSE).
