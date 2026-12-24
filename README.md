# Nashik Heritage Explorer — Premium Tourism & Local Heritage Platform

A full-stack luxury tourism and local heritage web application focused on **Nashik, Maharashtra**, built with **Python Flask, SQLAlchemy, Three.js, GSAP, AOS, Bootstrap 5, and Lucide Icons**.

## Features

- **Cinematic Editorial Homepage**: Full-screen parallax hero, search bar, live stats counters, skeleton shimmer loading, cultural highlights, travel guides, testimonials, and newsletter subscription.
- **Local Attractions Discovery**: Search, filter by category & corridor, pagination, Google Maps embeds, QR Monument Pass, visitor reviews & ratings, and save-to-favourites.
- **Cultural History & Heritage**: Interactive historical timeline, festivals & events, traditions, crafts, traditional cuisine, personalities, architecture, and folklore stories.
- **Interactive 3D Heritage Explorer (Three.js)**: Real-time WebGL architectural models for **Trimbakeshwar Temple**, **Pandavleni Caves**, and **Anjaneri Hill Fort** with `OrbitControls`, shadows, lighting mood presets (Daylight / Sunset / Night), loading progress indicator, and clickable historical hotspots.
- **Comprehensive Travel Guides**: Transport, accommodation, local dining, budgets, safety tips, and Marathi phrasebook.
- **Photo & Video Gallery**: Responsive masonry layout, category & media filtering, and full-screen lightbox with zoom & keyboard navigation.
- **Interactive Travel Itinerary Planner**: Day-wise schedule builder, add/remove/reorder stops, live budget & Haversine road-distance estimation, save/edit/delete via REST API, print layout, and **PDF export** (`jsPDF`).
- **Visitor Information & Contact**: Verified emergency contacts, help centres, hospitals, police stations, accessibility notes, local rules, and contact enquiry submission.
- **Multi-language UI**: Instant switch between **English**, **हिन्दी**, and **मराठी**.
- **AI Travel Assistant**: Built-in floating heritage guide powered by `/api/ai-assistant`.
- **Authentication & Role-Based Admin Dashboard**: Secure password hashing, CSRF protection, registration/login/logout, profile, favourites, saved itineraries, and full Admin CRUD console.

## Quick Setup (Windows / macOS / Linux)

```bash
# 1. Create & activate virtual environment
python -m venv venv
venv\Scripts\activate      # Windows PowerShell
# source venv/bin/activate  # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Seed database with Nashik heritage data
python seed.py

# 4. Run development server
python run.py
```

Open **http://127.0.0.1:5000** in your browser.

## Demo Accounts

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@nashikheritage.in` | `Admin@123` |
| **Traveller** | `traveler@nashikheritage.in` | `Travel@123` |

## REST API Endpoints

- `GET /api/destinations`
- `GET /api/attractions?q=&category=&destination_id=`
- `GET /api/attractions/<id>`
- `GET /api/heritage?section=`
- `GET /api/guides?category=`
- `GET /api/gallery?category=&type=`
- `GET /api/itineraries` *(auth required)*
- `POST /api/itineraries` *(auth required)*
- `PUT /api/itineraries/<id>` *(auth required)*
- `DELETE /api/itineraries/<id>` *(auth required)*
- `POST /api/reviews` *(auth required)*
- `POST /api/favourites/toggle` *(auth required)*
- `GET /api/weather`
- `POST /api/ai-assistant`

## Database Migrations & MySQL Production

Set `DATABASE_URL` in `.env`:
```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/nashik_heritage
```
Run Flask-Migrate:
```bash
set FLASK_APP=run.py
flask db init
flask db migrate -m "Initial schema"
flask db upgrade
python seed.py
```
