# CS50W Project 1 — Wiki

A wiki encyclopedia with Markdown support, built with Django as part of
<a href="https://cs50.harvard.edu/web/" target="_blank" rel="noopener noreferrer">CS50's Web Programming with Python and JavaScript</a>.  
You can visit a deployment on AWS Lightsail
<a href="https://django-wiki.0h9rah8ctatb4.sa-east-1.cs.amazonlightsail.com/" target="_blank" rel="noopener noreferrer">here</a>.

> **Specification:** <a href="https://cs50.harvard.edu/web/projects/1/wiki/" target="_blank" rel="noopener noreferrer"><https://cs50.harvard.edu/web/projects/1/wiki/></a>

## Demo

A video is **required** by the course

<a href="https://www.youtube.com/watch?v=lf18udRcDvY" target="_blank" rel="noopener noreferrer"><img src="https://img.youtube.com/vi/lf18udRcDvY/0.jpg" alt="django-wiki"></a>

## Features

- **Homepage** (`/`) — lists every page in the wiki, each linking to its entry.
- **Entries** (`/wiki/<title>/`) — renders a page's Markdown as HTML, with an
  _Edit entry_ link in the corner.
- **Search** (`/search/?q=`) — an exact (case-insensitive) title match opens the
  entry directly; a partial match returns a _Did you mean?_ list of candidates.
- **Create** (`/new-page/`) — publish a new page from a form; it is written to
  disk as a Markdown file.
- **Edit** (`/wiki/<title>/edit/`) — edit any existing page and save it in place.
- **Random** (`/random/`) — jump to a random page.
- **Markdown** — every entry is stored as a `.md` file under `entries/` and
  rendered at request time; no database rows are involved.

Every route is listed below:

| Route                 | Purpose                    |
| --------------------- | -------------------------- |
| `/`                   | Homepage listing all pages |
| `/wiki/`              | Redirect to the homepage   |
| `/wiki/<title>/`      | View an entry              |
| `/wiki/<title>/edit/` | Edit an entry              |
| `/search/?q=<query>`  | Search page titles         |
| `/new-page/`          | Create a new page          |
| `/random/`            | Open a random page         |

### Design decisions

- **Pages are files, not models.** `encyclopedia/models.py` is empty on purpose:
  each entry is a Markdown file in `entries/`, read and written through
  Django's default storage backend (`encyclopedia/util.py`).
- **Titles are case-insensitive.** `/wiki/git/`, `/wiki/Git/` and `/wiki/GIT/`
  all resolve to the same entry — the lookup tries the uppercase, lowercase and
  capitalized variants in turn.
- **No login required.** Following the specification, anyone can create and
  edit pages, so the wiki is openly writable by design.
- **No database records to seed.** `migrate` is still required, because
  sessions and flash messages are stored in SQLite.

## Files

| Path                                            | Purpose                                               |
| ----------------------------------------------- | ----------------------------------------------------- |
| `manage.py`                                     | Django management entry point                         |
| `wiki/settings.py`                              | Settings, secret key and static files                 |
| `wiki/urls.py`                                  | Root URLconf (mounts `admin/` and the app)            |
| `wiki/wsgi.py`, `wiki/asgi.py`                  | WSGI/ASGI entry points used by gunicorn               |
| `encyclopedia/views.py`                         | All views: index, entry, search, create, edit, random |
| `encyclopedia/util.py`                          | Storage helpers for reading and writing entries       |
| `encyclopedia/urls.py`                          | App routes                                            |
| `encyclopedia/models.py`                        | Empty — entries live on disk                          |
| `encyclopedia/templates/encyclopedia/`          | `layout`, `index`, `entry`, `edit`, `new-page`, …     |
| `encyclopedia/static/encyclopedia/`             | `styles.css` and `favicon.svg`                        |
| `entries/`                                      | The wiki content — one Markdown file per page         |
| `Dockerfile`                                    | Production image (gunicorn + whitenoise)              |
| `requirements.txt`, `pyproject.toml`, `uv.lock` | Dependencies                                          |
| `.env`                                          | Local secrets (git-ignored, never committed)          |
| `db.sqlite3`                                    | Local SQLite database (git-ignored)                   |

## Usage

The project is a standard Django app. Clone it, install the dependencies and
run the migrations:

```bash
# with uv
uv sync
uv run python manage.py migrate
uv run python manage.py runserver
```

```bash
# or with pip
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then visit <a href="http://localhost:8000" target="_blank">http://localhost:8000</a>.

A secret key is required — put one in a `.env` file in the project root:

```
DJANGO_SECRET_KEY=your-own-random-secret-key
```

To browse the Django admin at `/admin/`, create a superuser:

```bash
python manage.py createsuperuser
```

### Deployment

The app is deployed with Docker behind gunicorn, serving static files with
whitenoise:

```bash
docker build -t django-wiki .
docker run -p 8000:8000 -e DJANGO_SECRET_KEY="$DJANGO_SECRET_KEY" django-wiki
```

The container runs `migrate` on start-up, so the SQLite database is created
automatically.

## Specification checklist

Per the <a href="https://cs50.harvard.edu/web/projects/1/wiki/" target="_blank" rel="noopener noreferrer">official specs</a>:

- [x] **Homepage** — lists all wiki pages, each linking to its entry.
- [x] **Create** — `/new-page/` publishes a new page, saved as Markdown.
- [x] **Edit** — `/wiki/<title>/edit/` edits an existing page in place.
- [x] **Search** — `/search/?q=` looks up page titles.
- [x] **Markdown** — entries are stored as `.md` and rendered with `markdown2`.
- [x] **Extra credit** — _Did you mean?_ suggestions for partial matches, a
      random page, case-insensitive titles and a styled sidebar.
