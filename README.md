# VEDIC AI – Your Personal AI Astrologer

A complete, production-ready AI-powered Indian Vedic Astrology web platform featuring real Sidereal Lahiri astronomical calculations, divisional charts (D1, D9, D10, D7, D12, Moon, Bhava), Vimshottari Dasha, Ashtakoota Kundli Matching, dynamic Panchang, transit-based Horoscopes, WhatsApp-style multilingual AI consultation (Banglish, Bengali, Hindi, Hinglish, English, and Mixed), and a secure RBAC Admin Dashboard.

**All standard user astrology features are 100% free to access — no subscriptions or paywalls.**

---

## Key Capabilities

- **Real Vedic Astrology Engine** (`backend/app/astrology/`)
  - Sidereal Zodiac with Lahiri (Chitrapaksha), KP, and B.V. Raman Ayanamsa options
  - Swiss Ephemeris (`pyswisseph`) support when available + built-in high-precision Jean Meeus / VSOP87 / ELP-2000 astronomical solver
  - 7 Charts: **D1 Rashi**, **D9 Navamsa**, **D10 Dashamsa**, **D7 Saptamsa**, **D12 Dwadashamsa**, **Moon Chart**, **Bhava Chalit**
  - Both **North Indian** (diamond) and **South Indian** (fixed Rashi grid) interactive SVG visualizations
  - Full 12 House Lords, Planetary Dignities, Graha Drishti aspects, Retrograde indicators, Nakshatra & Pada
  - Real ReportLab **PDF Kundli Report** export
- **Multilingual & WhatsApp-Style Banglish AI** (`backend/app/ai/`)
  - Automatic language detection & matching response language for **Banglish**, **Bengali (বাংলা)**, **Hindi (हिंदी)**, **Hinglish**, **English**, and **Mixed** messages
  - Tolerates informal WhatsApp/SMS Banglish spellings (`amr`, `kmn`, `hbe`, `a6e`, `vlo`, `biya`, `krbo`, etc.)
  - Multi-turn context tracking (e.g., marriage follow-ups)
  - Grounded strictly in the user's calculated birth chart, Yogas, Doshas, Vimshottari Dasha, and live transits
  - Server-side configurable LLM providers: OpenAI, Ollama (local), custom OpenAI-compatible open-source LLMs, and built-in deterministic Vedic interpreter fallback
- **Panchang, Horoscope, Matching & Remedies**
  - Location- and date-specific Panchang (Tithi, Vara, Nakshatra, Yoga, Karana, Sunrise, Sunset, Moonrise, Moonset, Rahu Kaal, Yamaganda, Gulika Kaal, Abhijit Muhurat)
  - Transit-based Horoscope across Daily, Tomorrow, Weekly, Monthly, and Yearly views for all 12 Rashis
  - 36-Guna Ashtakoota Kundli Matching + Mangal Dosha comparison
  - Traditional Remedies with explicit non-medical / non-financial / non-certainty disclaimers
- **Security, RBAC & Admin Console**
  - Argon2id / bcrypt password hashing, JWT access tokens, rotating refresh tokens, HTTP-only cookies, sliding-window rate limiting, and security headers
  - 3 Roles: `USER`, `ADMIN`, `SUPER_ADMIN` (admin self-registration is blocked; initial Super Admin is provisioned via CLI bootstrap)
  - 15 normalized SQLAlchemy tables managed with Alembic migrations
  - Privacy-first Admin panel: admins cannot view private AI chat contents, password hashes, or access tokens

---

## Project Structure

```text
├── backend/
│   ├── app/
│   │   ├── ai/          # Banglish NLU, interpreter, LLM providers, chat service
│   │   ├── astrology/   # Ephemeris, Kundli, Dasha, Yogas/Doshas, Panchang, Horoscope, Matching, Remedies, Geocoding, PDF
│   │   ├── auth/        # Argon2/bcrypt, JWT, RBAC dependencies, auth service
│   │   ├── middleware/  # Rate limiting & security headers
│   │   ├── models/      # All 15 SQLAlchemy tables
│   │   ├── routes/      # FastAPI REST endpoints
│   │   ├── schemas/     # Pydantic request/response schemas
│   │   └── services/    # Activity & audit logging
│   ├── config/          # Environment settings
│   ├── migrations/      # Alembic database migrations
│   ├── tests/           # Pytest suite
│   ├── requirements.txt
│   └── run.py           # Server CLI & secure Super Admin bootstrap
├── frontend/
│   ├── src/
│   │   ├── admin/       # Admin & Super Admin panel
│   │   ├── chatbot/     # WhatsApp-style chat interface
│   │   ├── components/  # KundliChartSVG, LocationSearchInput, CosmicBackground, Navbar, Footer
│   │   ├── context/     # AuthContext, ThemeContext
│   │   ├── hooks/       # Web Speech voice input hook
│   │   ├── layouts/     # Responsive DashboardLayout (14 sidebar routes)
│   │   ├── pages/       # Landing, Auth, Dashboard, Kundli, Horoscope, Matching, Panchang, Dasha, Remedies, Profile, Settings
│   │   └── services/    # API client with auto token refresh
│   └── package.json
├── .env.example
├── DEPLOYMENT.md
└── render.yaml
```

---

## Quick Local Setup

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
```

Initialize the database with Alembic and bootstrap your Super Admin:

```bash
alembic upgrade head
python run.py bootstrap-superadmin
python run.py serve --reload
```

Backend runs at `http://127.0.0.1:8000` with interactive Swagger OpenAPI docs at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173` (with `/api` proxied to `http://127.0.0.1:8000`).

### 3. Running Tests

```bash
pytest backend/tests -v
```
