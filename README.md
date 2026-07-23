# AI Complaint Prioritization System

A Django-based complaint management system where users submit complaints
(by typing or speaking), a LangChain + Google Gemini pipeline analyzes and
prioritizes each one, and administrators track and resolve them from a
dashboard.

## Features

- Text or voice complaint submission (browser Web Speech API)
- AI analysis via LangChain + Google Gemini: summary, category, priority,
  reason, department, and a user-facing response message
- MySQL-backed `Complaint` model
- Admin dashboard with live stats (total / high / medium / low / pending / resolved)
- Filterable complaint table with priority badges
- Complaint detail page: status updates (In Progress / Resolved), admin notes, delete
- Responsive Bootstrap 5 UI

## Project layout

```
complaint_ai/
├── manage.py
├── requirements.txt
├── .env.example
├── complaint_ai/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py / asgi.py
├── chatbot/                # Main app
│   ├── models.py           # Complaint model
│   ├── views.py
│   ├── urls.py
│   ├── ai.py                # LangChain + Gemini pipeline
│   ├── forms.py
│   ├── admin.py
│   ├── management/commands/seed_admin.py
│   ├── templates/
│   └── static/
│       ├── css/style.css
│       └── js/voice.js      # Web Speech API microphone logic
└── media/
```

## Setup

### 1. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

`mysqlclient` requires MySQL's development headers to be installed on your
system first (e.g. `sudo apt install default-libmysqlclient-dev build-essential pkg-config`
on Debian/Ubuntu, or `brew install mysql-client pkg-config` on macOS).

### 2. Create the MySQL database

```sql
CREATE DATABASE complaint_ai_db CHARACTER SET utf8mb4;
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Set `DB_USER`, `DB_PASSWORD`, and most importantly `GEMINI_API_KEY`
(get one from https://ai.google.dev/). Never commit `.env` to version control.

### 4. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create an admin (staff) account

Either use the built-in helper:

```bash
python manage.py seed_admin --username admin --password your-strong-password
```

or the standard Django command:

```bash
python manage.py createsuperuser
```

Staff accounts are automatically routed to `/admin-dashboard/` on login;
regular accounts are routed to `/complaint/`.

### 6. Run the server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

## How the AI pipeline works (`chatbot/ai.py`)

1. Builds a `PromptTemplate` instructing Gemini to return **only JSON** with
   the fields `summary`, `category`, `priority`, `reason`, `department`,
   `response_message`.
2. Sends the complaint text through a LangChain `prompt | llm` chain using
   `ChatGoogleGenerativeAI`.
3. Extracts and parses the JSON from the model's response, stripping any
   markdown code fences.
4. Validates that `priority`, `category`, and `department` fall within the
   allowed values, applying safe defaults if not.
5. On any error (bad API key, network failure, malformed JSON), returns a
   safe fallback result (Medium priority, Administration department) so the
   complaint is still saved and visible for manual review — it never raises
   an exception up to the view.

## Notes

- The built-in Django admin is still available at `/django-admin/` for raw
  data management, separate from the custom `/admin-dashboard/` built for
  this project's workflow.
- Voice input requires a Chromium-based browser (Chrome, Edge) for best
  Web Speech API support; Firefox and Safari support vary.
- Remember to add real values to `.env` — the app will raise a clear error
  if `GEMINI_API_KEY` is missing when a complaint is submitted.
