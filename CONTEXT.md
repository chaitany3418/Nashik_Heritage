# CONTEXT.md — Nashik Heritage Explorer

Exhaustive technical, architectural, database, API, 3D, and frontend context for **Nashik Heritage Explorer**, a full-stack Tourism & Local Heritage platform focused on **Nashik, Maharashtra**.

---

## 1. Tech Stack & Dependencies (`requirements.txt`)

- **Backend**: Python 3.12, `Flask==3.1.0`, `Flask-SQLAlchemy==3.1.1`, `Flask-Login==0.6.3`, `Flask-WTF==1.2.2`, `Flask-Migrate==4.0.7`, `WTForms==3.2.1`, `email-validator==2.2.0`, `Werkzeug==3.1.3`, `python-dotenv==1.0.1`
- **Database Drivers**: SQLite (default dev via `sqlite:///nashik_heritage.db`), `PyMySQL==1.1.1` + `cryptography==44.0.0` (MySQL production via `DATABASE_URL`)
- **Frontend**: HTML5, CSS3, Bootstrap 5.3.3, Vanilla ES6+ JavaScript, GSAP 3.12.5 + ScrollTrigger, AOS 2.3.4, Swiper 11, Lucide Icons, jsPDF 2.5.1
- **3D Engine**: Three.js r128 + `OrbitControls`

---

## 2. Configuration & Security (`config.py`, `app/__init__.py`)

- **Config classes**: `DevelopmentConfig` (`DEBUG=True`), `ProductionConfig` (`DEBUG=False`, `SESSION_COOKIE_SECURE=True`).
- **Environment variables** (`.env` / `.env.example`):
  - `FLASK_ENV` (`development` | `production`)
  - `SECRET_KEY`
  - `DATABASE_URL` (e.g. `mysql+pymysql://username:password@localhost:3306/nashik_heritage`)
  - `OPENWEATHER_API_KEY` (optional live weather for `/api/weather`; falls back to seasonal Nashik estimate)
  - `GOOGLE_MAPS_API_KEY` (optional; embeds use standard Google Maps iframe URL)
- **Session & Upload Guards**:
  - `MAX_CONTENT_LENGTH = 16 MB`, `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = "Lax"`, `WTF_CSRF_TIME_LIMIT = 3600`, `REMEMBER_COOKIE_DURATION = 14 days`.
  - `after_request` security headers: `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`.
  - Global `CSRFProtect` enabled; JSON API endpoints (`POST /api/itineraries`, `PUT/DELETE /api/itineraries/<id>`, `POST /api/reviews`, `POST /api/favourites/toggle`, `POST /api/ai-assistant`) use `@csrf.exempt` with `@login_required` where needed.
- **Multi-Language i18n (`app/__init__.py`)**:
  - `TRANSLATIONS` dictionary in context processor supports `en` (English), `hi` (हिन्दी), and `mr` (मराठी), switched via `GET /set-language/<lang>`.

---

## 3. Database Models (`app/models/`)

1. **`User`** (`users`) — `user.py`
   - Fields: `id`, `full_name`, `username` (unique), `email` (unique), `password_hash`, `phone`, `bio`, `avatar_url`, `role` (`'user'` | `'admin'`), `is_active`, `preferred_language`, `reset_token`, `created_at`, `updated_at`.
   - Methods: `set_password()`, `check_password()`, `is_admin` property.
   - Relationships: `reviews`, `favourites`, `itineraries` (all `cascade="all, delete-orphan"`).

2. **`Destination`** (`destinations`) — `tourism.py`
   - Fields: `id`, `name` (unique), `slug` (unique), `region`, `tagline`, `description`, `image_url`, `latitude`, `longitude`, `best_season`, `is_featured`, `created_at`.
   - Relationships: `attractions`, `travel_guides`, `itineraries`.

3. **`Attraction`** (`attractions`) — `tourism.py`
   - Fields: `id`, `destination_id` (FK), `name` (unique), `slug` (unique), `category`, `short_description`, `description`, `historical_info`, `address`, `latitude`, `longitude`, `opening_hours`, `entry_fee`, `estimated_cost`, `recommended_duration_hrs`, `best_season`, `image_url`, `gallery_json`, `model_3d_key`, `model_3d_url`, `rating_avg`, `review_count`, `is_featured`, `is_popular`, `created_at`, `updated_at`.
   - Methods: `recalculate_rating()` averages approved reviews.
   - Categories (10): `Historical Monuments`, `Forts & Palaces`, `Temples`, `Museums`, `Waterfalls`, `Lakes`, `Mountains`, `Nature Parks`, `Religious Places`, `Cultural Destinations`.

4. **`Heritage`** (`heritage_entries`) — `tourism.py`
   - Fields: `id`, `title`, `section_type` (`timeline`, `tradition`, `art_craft`, `food`, `personality`, `architecture`, `story`), `era`, `year_label`, `summary`, `content`, `image_url`, `sort_order`, `created_at`.

5. **`CulturalEvent`** (`cultural_events`) — `tourism.py`
   - Fields: `id`, `name`, `month_season`, `location`, `description`, `highlights`, `image_url`, `is_major`, `created_at`.

6. **`TravelGuide`** (`travel_guides`) — `tourism.py`
   - Fields: `id`, `destination_id` (FK nullable), `title`, `category` (`Transport`, `Stay`, `Food`, `Budget`, `Safety`, `Language`, `Season`, `Recommendations`), `summary`, `content`, `how_to_reach`, `estimated_budget`, `best_time`, `language_tips`, `safety_tips`, `image_url`, `is_featured`, `created_at`.

7. **`Gallery`** (`gallery_items`) — `tourism.py`
   - Fields: `id`, `title`, `caption`, `category`, `media_type` (`'image'` | `'video'`), `media_url`, `thumbnail_url`, `location`, `photographer`, `aspect_hint` (`'landscape'` | `'portrait'` | `'tall'`), `created_at`.

8. **`Itinerary` / `ItineraryDay` / `ItineraryStop`** (`itineraries`, `itinerary_days`, `itinerary_stops`) — `itinerary.py`
   - `Itinerary`: `id`, `user_id` (FK), `destination_id` (FK nullable), `title`, `start_date`, `end_date`, `travelers_count`, `notes`, `estimated_budget`, `estimated_distance_km`, `is_public`, `created_at`, `updated_at`.
   - `ItineraryDay`: `id`, `itinerary_id` (FK), `day_number`, `day_date`, `theme`.
   - `ItineraryStop`: `id`, `day_id` (FK), `attraction_id` (FK nullable), `custom_title`, `stop_order`, `start_time`, `duration_hrs`, `estimated_cost`, `distance_from_prev_km`, `notes`.

9. **Interaction Models** (`interaction.py`)
   - `Review` (`reviews`): `id`, `user_id`, `attraction_id`, `rating` (1–5), `title`, `comment`, `is_approved`, `created_at`.
   - `Favourite` (`favourites`): `id`, `user_id`, `attraction_id`, `created_at` (unique constraint `uq_user_attraction_fav`).
   - `VisitorInformation` (`visitor_information`): `id`, `category`, `title`, `description`, `contact_number`, `address`, `hours`, `verification_status` (`Verified` | `Needs Verification`), `last_verified`, `created_at`.
   - `ContactEnquiry` (`contact_enquiries`): `id`, `name`, `email`, `phone`, `subject`, `message`, `status` (`new` | `in_progress` | `resolved`), `created_at`.
   - `NewsletterSubscriber` (`newsletter_subscribers`): `id`, `email` (unique), `created_at`.

---

## 4. Seeded Content Summary (`seed.py`)

Running `python seed.py` idempotently populates:
- **2 Users**: Admin (`admin@nashikheritage.in` / `Admin@123`) & Traveller (`traveler@nashikheritage.in` / `Travel@123`)
- **4 Destinations**: *Trimbakeshwar & Brahmagiri*, *Panchavati & Old Nashik*, *Pandavleni & Anjaneri Hills*, *Gangapur & Wine Country*
- **16 Attractions** (covering all 10 categories):
  - *Trimbakeshwar Temple*, *Pandavleni Caves*, *Anjaneri Fort*, *Sula Vineyards*, *Dugarwadi Waterfall*, *Ramkund & Panchavati Ghats*, *Kalaram Temple*, *Coin Museum (IIRNS)*, *Gangapur Dam & Backwaters*, *Harihar Fort*, *Someshwar Waterfall & Park*, *Muktidham Temple*, *Sundarnarayan Temple*, *Nandur Madhmeshwar Bird Sanctuary*, *Saptashrungi Garh*, *Gargoti Mineral Museum*
- **12 Heritage Entries**, **5 Cultural Events**, **8 Travel Guides**, **10 Gallery Items**, **11 Visitor Info Records**, **4 Reviews**, **1 Sample 2-Day Itinerary**.

---

## 5. Blueprints, Routes & REST APIs

| Blueprint | File | Key Endpoints |
| :--- | :--- | :--- |
| `main` | `app/routes/main.py` | `/`, `/set-language/<lang>`, `/visitor-info` (GET/POST enquiry), `/newsletter` (POST AJAX/form) |
| `auth` | `app/routes/auth.py` | `/login`, `/register`, `/forgot-password`, `/logout`, `/profile` |
| `attractions` | `app/routes/attractions.py` | `/attractions` (search/filter/paginate), `/attractions/<slug>` (detail + reviews + QR + map), `/attractions/<id>/favourite` |
| `heritage` | `app/routes/heritage.py` | `/heritage`, `/3d-explorer`, `/travel-guides`, `/gallery` |
| `itinerary` | `app/routes/itinerary.py` | `/itinerary` |
| `api` | `app/routes/api.py` | `GET /api/destinations`, `GET /api/attractions`, `GET /api/attractions/<id>`, `GET /api/heritage`, `GET /api/guides`, `GET /api/gallery`, `GET/POST /api/itineraries`, `PUT/DELETE /api/itineraries/<id>`, `POST /api/reviews`, `POST /api/favourites/toggle`, `GET /api/weather`, `POST /api/ai-assistant` |
| `admin` | `app/routes/admin.py` | `/admin/`, `/admin/attractions*`, `/admin/destinations*`, `/admin/heritage*`, `/admin/guides*`, `/admin/gallery*`, `/admin/visitor-info*`, `/admin/reviews*`, `/admin/users*`, `/admin/enquiries*` |

---

## 6. Frontend Modules & 3D Explorer (`app/static/`)

- **`css/style.css` & `css/admin.css`**:
  - Luxury palette: `#101B2D` (Deep Navy), `#D6AD60` (Heritage Gold), `#F8F5EF` (Warm Cream), `#FFFFFF`, `#252525` (Charcoal), `#315C48` (Forest Green).
  - Shimmer skeleton loading (`.skeleton`, `.skeleton-card`), masonry layout (`.masonry-grid`), print-ready itinerary media queries, and `prefers-reduced-motion` support.
- **`js/main.js`**:
  - Lucide icon hydration, AOS init, GSAP hero stagger + ScrollTrigger parallax, IntersectionObserver stat counters, skeleton reveal transition, `/api/weather` badge, AJAX newsletter, AJAX favourite toggles, and floating AI Travel Assistant widget.
- **`js/three-heritage.js`**:
  - Interactive WebGL scene (`OrbitControls`, `PCFSoftShadowMap`, `DirectionalLight` + `HemisphereLight`, responsive resize).
  - 3 detailed procedural 3D monument models with numbered 3D-to-2D projected hotspots:
    1. `trimbakeshwar`: Basalt plinth, corner lamp towers, Nagara stepped shikhara, golden kalasha, mandapa, Kushavarta Kund.
    2. `pandavleni`: Basalt cliff massif, Cave 18 horseshoe chaitya arch, Satavahana octagonal pillars, inner rock-cut stupa.
    3. `anjaneri`: Multi-tier Sahyadri plateau, fortified bastion & watchtower, hilltop Anjani Mata shrine, monsoon cistern pond.
  - Controls: Auto-rotate toggle, Reset Camera, Daylight / Sunset / Night lighting moods, animated loading progress bar.
- **`js/itinerary.js`**:
  - Day-wise stop builder, up/down reordering, live per-person/total budget & Haversine road-distance calculation, REST API save/edit/delete, Print, and `jsPDF` PDF export.
- **`js/gallery.js` & `js/heritage.js`**:
  - Gallery lightbox with click-to-zoom, YouTube video embed support, and keyboard (`Esc`, `ArrowLeft`, `ArrowRight`) navigation; Heritage section tab filtering.

---

## 7. Run & Migration Commands

```powershell
# Local development (SQLite)
cd d:\chitu
.\venv\Scripts\python.exe seed.py
.\venv\Scripts\python.exe run.py
```

```powershell
# Production MySQL migrations
$env:FLASK_APP = "run.py"
$env:DATABASE_URL = "mysql+pymysql://user:password@localhost:3306/nashik_heritage"
.\venv\Scripts\flask.exe db init
.\venv\Scripts\flask.exe db migrate -m "Initial schema"
.\venv\Scripts\flask.exe db upgrade
.\venv\Scripts\python.exe seed.py
```
