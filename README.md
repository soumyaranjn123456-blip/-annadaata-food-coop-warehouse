# Annadaata Food Co-op Warehouse

A Django-based web application for managing warehouse operations, store listings, buying/selling workflows, user authentication, and informational pages.

## Project Structure

- `Warehouse/` — Django project configuration (`settings.py`, `urls.py`, `wsgi.py`)
- `basic/` — Landing page, login/signup templates, base layout, and static assets (`css`, `fonts`)
- `store/` — Warehouse/store inventory views, models, and templates
- `buy/` — Buying workflow views, models, and templates
- `sell/` — Selling workflow views, models, and templates
- `more/` — Additional features, forms, and pages
- `aboutus/` — About Us page and views
- `media/` — Uploaded/project media assets (e.g., `farm.jpg`)
- `manage.py` — Django management CLI

## Prerequisites

- Python 3.x (compiled `.pyc` artifacts in the archive indicate Python 3.5 originally, though a modern compatible Python/Django environment may be needed locally)
- `pip` and virtual environment (`venv`)

## Setup & Run

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 2. Install Django (and any required dependencies)
pip install django

# 3. Apply database migrations
python manage.py migrate

# 4. Run the development server
python manage.py runserver
