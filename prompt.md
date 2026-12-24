# Prompt History & Work Log — Nashik Heritage Explorer

This file records every prompt from the start of the project in chronological order, along with the exact work, files, and fixes produced for each prompt.

---

## 1. Master Build Prompt — Full-Stack Tourism & Local Heritage Website
**Prompt Summary:**
> Build a premium, responsive Tourism & Local Heritage website (*Nashik Heritage Explorer*) using Flask, SQLAlchemy, Three.js, GSAP, AOS, Bootstrap 5, Swiper.js, and Lucide Icons with homepage, attractions, cultural history, 3D explorer, travel guides, gallery, interactive itinerary planner, visitor info, authentication, admin dashboard, skeleton loading, and REST APIs.

**Work Done:**
- Created project configuration and entry files: `requirements.txt`, `config.py`, `run.py`, `.env.example`, `README.md`.
- Built 14+ SQLAlchemy relational models in `app/models/` (`user.py`, `tourism.py`, `itinerary.py`, `interaction.py`).
- Implemented Flask-WTF forms (`app/forms.py`) and 7 modular Blueprints (`app/routes/`: `main.py`, `auth.py`, `attractions.py`, `heritage.py`, `itinerary.py`, `api.py`, `admin.py`).
- Created luxury editorial CSS (`app/static/css/style.css`, `admin.css`) with Deep Navy (`#101B2D`), Heritage Gold (`#D6AD60`), Warm Cream (`#F8F5EF`), and Forest Green (`#315C48`), plus CSS shimmer skeleton loaders and print styles.
- Built frontend JS modules (`app/static/js/`: `main.js`, `three-heritage.js`, `itinerary.js`, `gallery.js`, `heritage.js`) including interactive Three.js 3D models for Trimbakeshwar Temple, Pandavleni Caves, and Anjaneri Fort, day-wise itinerary planner with `jsPDF` export, masonry lightbox, and AI Travel Assistant widget.
- Built all Jinja2 templates (`app/templates/`), created `seed.py`, installed dependencies into `venv`, seeded `nashik_heritage.db`, and verified 34 routes/APIs.

---

## 2. Full Content Fill
**Prompt:**
> `make a full context fill ASAP`

**Work Done:**
- Expanded `seed.py` and re-seeded `nashik_heritage.db` so every category filter across the site has real data:
  - **16 Attractions** covering all 10 categories (added *Sundarnarayan Temple*, *Nandur Madhmeshwar Bird Sanctuary*, *Saptashrungi Garh*, *Gargoti Mineral Museum*).
  - **8 Travel Guides** covering all 8 categories (added *Best Seasons* and *48-Hour Weekend Recommendations*).
  - **5 Cultural Events** (added *Gudi Padwa Heritage Procession*).
  - **11 Visitor Information Records** covering all 11 categories (added *Approved Heritage & Vineyard Stays* and *Authentic Nashik Dining Hubs*).

---

## 3. Create `CONTEXT.md`
**Prompt:**
> `Make A Context.md fill`

**Work Done:**
- Created `CONTEXT.md` summarizing the tech stack, design tokens, directory layout, database schema, seeded totals, web routes, REST APIs, and run/credential details.

---

## 4. Expand `CONTEXT.md` with Full Project Context
**Prompt:**
> `add all context init`

**Work Done:**
- Expanded `CONTEXT.md` with exhaustive technical documentation: exact dependency versions, environment variables, security headers, CSRF rules, EN/HI/MR i18n dictionary, full column-level schemas for all models, Three.js 3D monument specifications, and MySQL `flask db` migration commands.

---

## 5. Real Photographs in Gallery
**Prompt:**
> `in galary add real images not ai genrated`

**Work Done:**
- Sourced and downloaded **10 real Wikimedia Commons photographs** of Nashik landmarks into `app/static/images/gallery/` (`trimbakeshwar.jpg`, `pandavleni.jpg`, `anjaneri.jpg`, `ramkund.jpg`, `sula_vineyards.jpg`, `dugarwadi.jpg`, `harihar_fort.jpg`, `gangapur_dam.jpg`, `kalaram_temple.jpg`, `someshwar_waterfall.jpg`).
- Updated `Gallery` entries in `seed.py` and `nashik_heritage.db` to serve these local real photographs, and verified `/gallery` and `/api/gallery`.

---

## 6. Real Photographs on Destinations & Attractions Pages
**Prompt:**
> `in destination page remove fake images add real images`

**Work Done:**
- Downloaded **6 additional real Wikimedia Commons photographs** (`muktidham.jpg`, `sundarnarayan.jpg`, `nandur_madhmeshwar.jpg`, `saptashrungi.jpg`, `gargoti_museum.jpg`, `coin_museum.jpg`) into `app/static/images/gallery/`.
- Updated all **4 Destinations** and **16 Attractions** in `seed.py` and `nashik_heritage.db` to use real local photographs instead of stock URLs.

---

## 7. Fix Login Page & Test All Pages
**Prompt:**
> `login page does not work test all page are working`

**Work Done:**
- Updated `LoginForm` (`app/forms.py`) and `/login` (`app/routes/auth.py`) to accept **either email or username**.
- Added inline field validation errors and CSRF session error notices to `app/templates/login.html` and `app/templates/register.html`.
- Added one-click **Fill Admin** and **Fill Traveller** buttons on `login.html`.
- Verified CSRF login (by username and email), logout, and all 35 public, admin, and API routes return `200 OK`.

---

## 8. Push Repository to GitHub
**Prompt:**
> `push to this repo https://github.com/chaitany3418/Nashik_Heritage.git`

**Work Done:**
- Created `.gitignore` (excluding `venv/`, `__pycache__/`, `.env`, `*.db`), initialized Git on branch `main`, and committed all 71 project files (`8c7e68c`).
- Attempted `git push -u origin main`, identified GitHub `403` permission denial for `swadipkawade`, and provided authentication/collaborator steps.

---

## 9. Generate Vercel `SECRET_KEY`
**Prompt:**
> `give a scecrete key for push to vercel`

**Work Done:**
- Generated a cryptographically secure `SECRET_KEY` using `secrets.token_hex(32)` and documented how to configure `SECRET_KEY`, `FLASK_ENV`, and `DATABASE_URL` in Vercel Environment Variables.

---

## 10. Fix Vercel Build Error (`FLASK_ENTRYPOINT_NOT_FOUND`)
**Prompt:**
> `Error: [FLASK_ENTRYPOINT_NOT_FOUND] No Flask entrypoint found in default locations, but found potential entrypoints: run.py (variable: app)`

**Work Done:**
- Added `pyproject.toml` with `[tool.vercel] entrypoint = "run:app"`.
- Updated `config.py` and `app/__init__.py` to use `/tmp` for SQLite and uploads when running on Vercel's read-only filesystem (`53b8fda`).

---

## 11. Fix Vercel Cold-Start Missing Table (`500 FUNCTION_INVOCATION_FAILED`)
**Prompt:**
> `500 FUNCTION_INVOCATION_FAILED (bom1::fg6dr-1798105419515-5fe15dbec76e)`

**Work Done:**
- Reproduced `sqlite3.OperationalError: no such table: attractions` when `run:app` is imported instead of executed as `__main__`.
- Extracted `seed_database()` in `seed.py` and wired automatic `db.create_all()` + seeding inside `create_app()` (`1df0d48`).

---

## 12. Harden Vercel Serverless DB Initialization
**Prompt:**
> `500 FUNCTION_INVOCATION_FAILED (bom1::llzs4-1798105534561-2d4597342e25)`

**Work Done:**
- Moved `seed_database()` into `app/seed_data.py` to avoid root-level import issues.
- Guarded `_resolve_db_uri()` in `config.py` so relative `sqlite:` URLs on Vercel always resolve to `/tmp/nashik_heritage.db`.
- Switched to lazy `before_request` DB initialization in `app/__init__.py` and added `GET /api/health` in `app/routes/api.py` (`7288ba5`).

---

## 13. Debug Persistent Vercel `500 FUNCTION_INVOCATION_FAILED`
**Prompt:**
> `Debug this error: 500 FUNCTION_INVOCATION_FAILED (bom1::lglqm-1798105874882-49ae625554cb)`

**Work Done:**
- Added diagnostic error reporting to `/api/health` (`e06c497`) and startup traceback capture in `run.py` (`cdd6543`).
- Removed `[project]` from `pyproject.toml` so Vercel's Python builder installs `requirements.txt` (`11b757d`).

---

## 14. Fix Vercel Entrypoint & Concurrent Seeding Race Condition
**Prompt:**
> `500 FUNCTION_INVOCATION_FAILED (bom1::cswpt-1798106055091-45deff7f93b2)`

**Work Done:**
- Replaced `pyproject.toml` with Vercel's standard root `index.py` entrypoint (`from run import app`, commit `03be730`).
- Identified the exact runtime error via `/api/health`: `sqlite3.IntegrityError: UNIQUE constraint failed: users.username` caused by two concurrent cold-start requests seeding `/tmp/nashik_heritage.db` simultaneously.
- Added `threading.Lock()` and an `IntegrityError` rollback guard to `ensure_db_ready()` in `app/__init__.py` (`8d46dc5`).
- Verified all 11 live endpoints on `https://nashik-heritage-a2xc.vercel.app/` return **HTTP 200** and `/api/health` reports `{"attractions": 16, "destinations": 4, "status": "ok"}`.

---

## 15. Create `prompt.md`
**Prompt:**
> `make a prompt.md that will have all the prompts from starting which contailn what prompt do what work`

**Work Done:**
- Created `prompt.md` documenting all prompts from the start of the project and the work performed for each.
