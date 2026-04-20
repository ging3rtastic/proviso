# Deploying Proviso to Render

## Overview

Proviso deploys as a single Render web service using SQLite. Because Render's free tier has an **ephemeral filesystem**, the database is wiped on every deploy. The build script re-seeds demo data automatically each time.

---

## Prerequisites

- A [Render](https://render.com) account
- This repo pushed to GitHub or GitLab

---

## Steps

### 1. Push to GitHub

Make sure your latest code (including `render.yaml`, `build.sh`) is pushed to your repo.

### 2. Connect repo on Render

1. Go to [dashboard.render.com](https://dashboard.render.com)
2. Click **New → Blueprint**
3. Connect your GitHub account and select the `proviso` repo
4. Render will detect `render.yaml` and pre-fill the service config
5. Click **Apply**

Alternatively, use **New → Web Service** and configure manually (see below).

---

## Manual Web Service Setup (if not using render.yaml)

| Setting | Value |
|---|---|
| **Environment** | Python |
| **Build Command** | `./build.sh` |
| **Start Command** | `uv run gunicorn config.wsgi:application` |
| **Plan** | Free |

### Environment Variables

Set these in the Render dashboard under **Environment**:

| Key | Value |
|---|---|
| `SECRET_KEY` | Generate a random value (Render can auto-generate) |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `.onrender.com` |

---

## What the Build Does

`build.sh` runs on every deploy:

1. Installs `uv`
2. Installs Python dependencies via `uv sync`
3. Runs `collectstatic` — copies static files to `staticfiles/`
4. Runs `migrate` — applies any pending migrations
5. Runs `seed_demo` — seeds sites, ingredients, and recipes

---

## Limitations

- **SQLite is ephemeral** — data entered via the UI (requisitions, orders) is lost on each deploy/restart. This is fine for a demo.
- If you need persistent data, add a Render PostgreSQL database and update `DATABASES` in `settings.py`.

---

## Checking Logs

In the Render dashboard, click your service → **Logs** tab to see build output and runtime errors.