# Proviso — CLAUDE.md

## What is Proviso?
A food provisioning and procurement coordination app for a multi-site food organisation.
Sites request ingredients (requisitions) and/or run meals from a recipe catalogue.
Everything aggregates into a master shopping list with per-site allocation tracking.

**Read before doing anything else:**
- `docs/ARCHITECTURE.md` — models, app structure, data flow
- `docs/DECISIONS.md` — why things are the way they are (check before proposing changes)
- `docs/PROGRESS.md` — what is done, what is next, known issues
- `docs/SEEDING.md` — recipe import rules, ingredient normalisation, edge cases (read before touching seed_recipes command)

---

## Tech Stack
| Layer | Choice |
|---|---|
| Backend | Django 5.x |
| Frontend | HTMX + Alpine.js + Tailwind CSS + DaisyUI |
| DB | PostgreSQL (Supabase in prod, local pg in dev) |
| Deployment | Render (free tier initially) |
| Forms | django-crispy-forms + crispy-tailwind |
| CSS build | Tailwind CLI (standalone binary, no Node required) |
| Package manager | uv (`pyproject.toml`) |

**No React. No DRF. No Celery. Keep it simple.**

---

## Project Structure