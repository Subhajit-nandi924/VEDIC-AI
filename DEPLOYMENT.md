# VEDIC AI – Production Deployment Guide

This guide covers deploying **VEDIC AI** to **Vercel** (Frontend), **Render** (FastAPI Backend), and **PostgreSQL** (Managed Database).

---

## 1. Security Pre-Flight Checklist

- Never commit `.env` files, API keys, or database credentials to Git.
- Generate strong random 48+ byte secrets for `JWT_SECRET_KEY` and `JWT_REFRESH_SECRET_KEY`:
  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(48))"
  ```
- Set `APP_ENV=production`, `DEBUG=false`, `COOKIE_SECURE=true`, and `COOKIE_SAMESITE=none` (if frontend and backend are on separate domains like `vercel.app` and `onrender.com`).

---

## 2. Database Setup (PostgreSQL)

1. Provision a managed PostgreSQL database (Render PostgreSQL, Supabase, Neon, or RDS).
2. Copy the connection string into `DATABASE_URL` using the SQLAlchemy + psycopg2 driver format:
   ```text
   postgresql+psycopg2://USER:PASSWORD@HOST:5432/vedic_ai
   ```
3. Run Alembic migrations against PostgreSQL:
   ```bash
   cd backend
   alembic upgrade head
   ```

---

## 3. Secure Super Admin Bootstrap

Public admin registration is disabled by design. Provision the first `SUPER_ADMIN` using the CLI command on the backend host (Render Shell or local tunnel to production DB):

```bash
cd backend
python run.py bootstrap-superadmin
```

You can also pass environment variables non-interactively in a one-off job and clear them afterward:

```bash
SUPERADMIN_EMAIL="admin@yourdomain.com" SUPERADMIN_NAME="Platform Owner" SUPERADMIN_PASSWORD="StrongPassword123!" python run.py bootstrap-superadmin
```

---

## 4. Backend Deployment (Render)

You can deploy directly using `render.yaml` or configure a Render Web Service:

- **Root Directory**: `backend`
- **Build Command**:
  ```bash
  pip install -r requirements.txt && pip install pyswisseph && alembic upgrade head
  ```
  *(If you do not wish to compile `pyswisseph`, `pip install -r requirements.txt && alembic upgrade head` works out of the box with the built-in analytical VSOP87/ELP-2000 solver.)*
- **Start Command**:
  ```bash
  uvicorn app.main:app --host 0.0.0.0 --port $PORT
  ```
- **Required Environment Variables**:
  - `APP_ENV=production`
  - `DEBUG=false`
  - `DATABASE_URL=<your-postgresql-url>`
  - `JWT_SECRET_KEY=<random-secret>`
  - `JWT_REFRESH_SECRET_KEY=<random-refresh-secret>`
  - `FRONTEND_URL=https://your-app.vercel.app`
  - `CORS_ORIGINS=https://your-app.vercel.app`
  - `COOKIE_SECURE=true`
  - `COOKIE_SAMESITE=none`
  - `AI_PROVIDER=auto` (plus `OPENAI_API_KEY`, `OLLAMA_BASE_URL`, or `CUSTOM_LLM_BASE_URL` if using an external LLM)

---

## 5. Frontend Deployment (Vercel)

1. Import the repository into Vercel and set **Root Directory** to `frontend`.
2. Framework Preset: **Vite** (`npm run build`, output directory `dist`).
3. Set Environment Variable in Vercel:
   - `VITE_API_BASE_URL=https://your-backend.onrender.com`
4. `frontend/vercel.json` is preconfigured with SPA fallback rewrites so routes like `/dashboard`, `/dashboard/ai-astrologer`, and `/admin` work on direct reload.

---

## 6. Key REST API Endpoints

| Group | Method & Path | Access |
|---|---|---|
| Auth | `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`, `POST /api/auth/refresh`, `POST /api/auth/forgot-password`, `POST /api/auth/reset-password`, `GET /api/auth/me` | Public / Auth |
| Profile | `GET /api/dashboard/summary`, `GET /api/profile`, `PATCH /api/profile`, `POST /api/profile/change-password`, `DELETE /api/profile` | Authenticated |
| Kundli | `GET /api/locations/search`, `POST /api/kundli/preview`, `POST /api/kundli/generate`, `GET /api/kundli/my`, `GET /api/kundli/{id}`, `GET /api/kundli/{id}/pdf`, `DELETE /api/kundli/{id}` | Public preview / Auth |
| AI Chat | `POST /api/ai/chat`, `GET /api/ai/conversations`, `GET /api/ai/conversations/{id}`, `PATCH /api/ai/conversations/{id}`, `POST /api/ai/conversations/{id}/clear`, `DELETE /api/ai/conversations/{id}` | Authenticated (isolated) |
| Astrology | `GET /api/panchang`, `GET /api/horoscope`, `POST /api/kundli/matching`, `GET /api/kundli/matching/history`, `GET /api/remedies`, `GET /api/announcements` | Public / Auth |
| Admin | `GET /api/admin/dashboard`, `GET /api/admin/users`, `GET /api/admin/users/{id}`, `PATCH /api/admin/users/{id}/status`, `DELETE /api/admin/users/{id}`, `GET /api/admin/users/export/csv`, `GET /api/admin/activity`, `GET /api/admin/analytics`, `GET/POST/DELETE /api/admin/announcements` | `ADMIN` / `SUPER_ADMIN` |
| Super Admin | `GET/POST /api/admin/admins`, `PATCH/DELETE /api/admin/admins/{id}`, `GET/PATCH /api/admin/settings`, `GET /api/admin/audit-logs` | `SUPER_ADMIN` only |

Full OpenAPI interactive specification is served at `/docs` and `/redoc`.
