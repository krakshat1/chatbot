# Chatbot — Tree-Based Conversational System

A Django web application that powers a fully customizable chatbot using a tree/node structure. Admins train the bot by adding parent-child menu nodes through a web interface — no retraining, no model files, just database entries.

---

## How It Works

The chatbot navigates a tree of `Node` objects stored in the database:

```
Root Node: "loan"
  ├── "home loan"
  │     ├── "eligibility"
  │     └── "interest rates"
  └── "personal loan"
        ├── "documents required"
        └── "apply now"
```

A user types "loan" → bot returns ["home loan", "personal loan"]. User picks "home loan" → bot returns ["eligibility", "interest rates"]. No ML model needed — the response logic is pure tree traversal.

---

## Features

- **Admin training interface** — add/edit/delete menu nodes from a web UI (`/trained/`)
- **Customizable appearance** — upload bot avatar, set heading and color theme from admin panel
- **Hierarchical menus** — unlimited nesting depth via self-referential foreign key
- **JSON intent store** — optional JSON-based intent/response pairs (`/question/`)
- **REST-style responses** — all chatbot responses are JSON, easy to embed in any frontend

---

## Quickstart

```bash
# 1. Clone
git clone https://github.com/krakshat1/chatbot.git
cd chatbot

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env — set SECRET_KEY at minimum
# Leave DB_ENGINE blank to use SQLite (easiest for local dev)

# 4. Run migrations
python manage.py migrate

# 5. Create admin user
python manage.py createsuperuser

# 6. Start server
python manage.py runserver
```

Open `http://localhost:8000` to see the chatbot.
Open `http://localhost:8000/admin` to manage data.

---

## Training the Bot

1. Go to `/trained/` — add top-level menu items (e.g. "products", "support")
2. Go to `/train2/` — add child nodes under each parent with an optional answer text
3. The chatbot immediately reflects your changes — no restart needed

---

## API Endpoints

| Method | URL | Description |
|---|---|---|
| `GET/POST` | `/home/?query=<text>` | Returns child nodes for a given query |
| `GET` | `/show_chatbot/<node_name>/` | Returns children for a named node |
| `POST` | `/question/` | Add a JSON intent entry |
| `GET` | `/trained/` | Training interface |
| `GET` | `/admin/` | Django admin |

**Example response:**
```json
GET /home/?query=loan
{ "Bot": ["home loan", "personal loan", "car loan"] }
```

---

## Configuration

All sensitive settings are loaded from `.env`:

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | Yes | Django secret key |
| `DEBUG` | No | `True` or `False` (default `True`) |
| `DB_ENGINE` | No | Leave blank for SQLite; set `django.db.backends.mysql` for MySQL |
| `DB_NAME` | If MySQL | Database name |
| `DB_USER` | If MySQL | Database user |
| `DB_PASSWORD` | If MySQL | Database password |
| `DB_HOST` | If MySQL | Database host (default `localhost`) |
| `DB_PORT` | If MySQL | Database port (default `3306`) |

---

## Project Structure

```
chatbot/
├── chatbot_project/        # Main chatbot app (views, models, urls)
│   ├── views.py            # chatBot, show_chatbot, question endpoints
│   ├── models.py           # Response model
│   └── urls2.py            # URL routing for chatbot
├── trained/                # Admin training interface
│   ├── views.py            # Node CRUD, upload, dynamic forms
│   ├── models.py           # Node, Admin_panel, user_panel models
│   └── urls.py             # Training URLs
├── project/                # Django project config
│   ├── settings.py         # Settings (env-driven)
│   └── urls.py             # Root URL config
├── templates/              # HTML templates
├── xhtml/                  # Static frontend assets
├── manage.py
├── requirements.txt
└── .env.example
```

---

## License

MIT
