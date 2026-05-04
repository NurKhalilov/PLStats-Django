# Premier League Stats API

A Django REST API that ingests Premier League match CSVs and serves match data, team/season lookups, and a computed league standings table.

---

## A few notes

I chose a simpler architecture here (no services, no abstract repositories or interfaces) because the project seemed small and adding more layers would be over-engineering. Also I added environment variables directly to the docker-compose file instead of wrapping them into `${VARIABLE}` so the main purpose of the project is clear — how it works.

---

## Tech stack

- Python 3.13, Django 6, Django REST Framework
- PostgreSQL (via psycopg2)
- docker-compose for running the database
- drf-spectacular for auto-generated Swagger docs

---

## Running locally

### 1. Prerequisites

You need PostgreSQL running somewhere on port 5432. The easiest way is to start just the database container:

```bash
docker compose up -d db
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment

Copy the example and edit if needed:

```bash
cp .env.example .env
```

The defaults in `.env.example` work out of the box with the docker-compose database:

```
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_URL=DATABASE_URL=postgres://postgres:postgres@localhost:5432/plstats
```

### 4. Apply migrations

```bash
python manage.py migrate
```

### 5. Import a season

```bash
python manage.py import_csv 2018-2019.csv --season 2018-19
```

You can import as many seasons as you like. The command skips duplicates and malformed rows automatically.

### 6. Start the server

```bash
python manage.py runserver
```

API is available at `http://127.0.0.1:8000/api/`.

---

## Running with Docker (full stack)

This runs both the database and the Django app in containers.

```bash
docker compose up --build
```

The web container automatically runs migrations on startup. To import data:

```bash
docker compose exec web python manage.py import_csv 2018-2019.csv --season 2018-19
```

> **Note:** `docker compose down -v` removes the database volume and all data. Run the import again after rebuilding.

---

## API documentation

Interactive docs are available once the server is running:

| URL | Description |
|---|---|
| `/api/docs/` | Swagger UI — try requests directly in the browser |
| `/api/redoc/` | ReDoc — cleaner read-only reference |
| `/api/schema/` | Raw OpenAPI schema (JSON/YAML) |

---

## Endpoints

### `GET /api/matches/`

Returns a paginated list of matches. Each item is intentionally slim — use the detail endpoint for the full breakdown.

**Example response:**

```json
{
  "count": 380,
  "page_size": 60,
  "next": "http://localhost:8000/api/matches/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "season": { "id": 1, "name": "2018-19" },
      "home_team": { "id": 14, "name": "Man United" },
      "away_team": { "id": 10, "name": "Leicester" },
      "date": "2018-08-10",
      "div": "E0",
      "home_goals": 2,
      "away_goals": 1
    }
  ]
}
```

**Filters:**

| Param | Type | Description |
|---|---|---|
| `season` | string | Exact season name (case-insensitive), e.g. `2018-19` |
| `season_id` | integer | Season by ID |
| `home_team` | string | Home team name contains (case-insensitive) |
| `home_team_id` | integer | Home team by ID |
| `away_team` | string | Away team name contains (case-insensitive) |
| `away_team_id` | integer | Away team by ID |
| `date_from` | date | Matches on or after this date (`YYYY-MM-DD`) |
| `date_to` | date | Matches on or before this date (`YYYY-MM-DD`) |
| `referee` | string | Referee name contains (case-insensitive) |
| `ordering` | string | See ordering section below |

---

### `GET /api/matches/{id}/`

Returns full detail for a single match — all stats, cards, corners, shots, referee, etc.

**Example response:**

```json
{
  "id": 1,
  "season": { "id": 1, "name": "2018-19" },
  "home_team": { "id": 14, "name": "Man United" },
  "away_team": { "id": 10, "name": "Leicester" },
  "date": "2018-08-10",
  "div": "E0",
  "full_time_home_goals": 2,
  "full_time_away_goals": 1,
  "full_time_result": "H",
  "half_time_home_goals": 1,
  "half_time_away_goals": 0,
  "half_time_result": "H",
  "referee": "A Marriner",
  "home_shots": 8,
  "away_shots": 13,
  "home_shots_on_target": 6,
  "away_shots_on_target": 4,
  "home_fouls": 11,
  "away_fouls": 8,
  "home_corners": 2,
  "away_corners": 5,
  "home_yellow_cards": 2,
  "away_yellow_cards": 1,
  "home_red_cards": 0,
  "away_red_cards": 0
}
```

---

### `GET /api/standings/?season=2018-19`

Returns the full league table for a season. Ordering follows football rules: points first, then goal difference, then goals scored.

The `season` parameter is required and must follow the `YYYY-YY` format.

**Example response:**

```json
[
  {
    "position": 1,
    "team": "Man City",
    "matches_played": 38,
    "wins": 32,
    "draws": 2,
    "losses": 4,
    "goals_for": 95,
    "goals_against": 23,
    "goal_difference": 72,
    "points": 98,
    "form": ["W", "W", "W", "W", "W"]
  }
]
```

`form` lists the last 5 results oldest → newest. `W` = win, `D` = draw, `L` = loss.

**Possible errors:**

| Status | Reason |
|---|---|
| `400` | `season` param missing or not in `YYYY-YY` format |
| `404` | Season exists in the right format but has no data |

---

### `GET /api/seasons/`

Lists all seasons that have been imported.

```json
[
  { "id": 1, "name": "2017-18" },
  { "id": 2, "name": "2018-19" }
]
```

---

### `GET /api/teams/`

Lists all teams across all imported seasons.

```json
[
  { "id": 1, "name": "Arsenal" },
  { "id": 2, "name": "Bournemouth" }
]
```

---

### `POST /api/upload/`

Imports a CSV file for a given season. Accepts `multipart/form-data`.

**Request fields:**

| Field | Type | Description                                      |
|---|---|--------------------------------------------------|
| `file` | file | The CSV format must match the layout (columns: `Date`, `HomeTeam`, `AwayTeam`, `FTHG`, `FTAG`, `FTR`, etc.).                            |
| `season` | string | Season label in `YYYY-YY` format, e.g. `2018-19` |

**Example response (`201`):**

```json
{
  "season": "2018-19",
  "imported": 380,
  "skipped": 0
}
```

`skipped` counts rows that were either duplicates or couldn't be parsed.

**curl example:**

```bash
curl -X POST http://localhost:8000/api/upload/ \
  -F "file=@2018-2019.csv" \
  -F "season=2018-19"
```

---

## Pagination

Paginated endpoints (`/api/matches/`, `/api/seasons/`, `/api/teams/`) all return the same envelope:

```json
{
  "count": 380,
  "page_size": 60,
  "next": "http://localhost:8000/api/matches/?page=2",
  "previous": null,
  "results": []
}
```

| Field               | Description |
|---------------------|---|
| `count`             | Total number of records matching the current filters |
| `page_size`         | Number of records in this page |
| `next` / `previous` | Links to adjacent pages, `null` if there are none |

**Pagination query params:**

| Param | Default | Description |
|---|---|---|
| `page` | `1` | Page number |
| `page_size` | `60` | Items per page |

---

## Ordering

Matches support ordering via the `ordering` query param. Prefix with `-` for descending.

```
GET /api/matches/?ordering=-date           # newest first
GET /api/matches/?ordering=home_team__name # alphabetical by home team
GET /api/matches/?ordering=season__name,-date
```

Available ordering fields:

- `date`
- `home_team__name`
- `away_team__name`
- `season__name`