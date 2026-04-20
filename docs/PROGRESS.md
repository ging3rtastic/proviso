# Proviso — Progress

## Current Status
**Phase:** 1 — Vertical Slice  
**Active Task:** Building out app CRUD

---

## ✅ Done
- [x] Django project scaffold (`config/`, `apps/` structure) — all 5 apps created under `apps/`
- [x] Install and configure dependencies — `django-crispy-forms`, `crispy-tailwind`, `psycopg2-binary`, `django-environ`, `whitenoise` via uv
- [x] Base template — `templates/base.html` with DaisyUI, HTMX CDN, Alpine.js CDN
- [x] `static/css/input.css` with Tailwind + DaisyUI directives
- [x] `config/settings.py` updated — INSTALLED_APPS, crispy config, STATICFILES_DIRS
- [x] `config/urls.py` ready with app includes (commented, ready to enable per app)

---

## 🔄 In Progress
_(nothing active)_

---

## 📋 Phase 1 — Vertical Slice (MVP Loop)
Goal: Recipe → select for site → generate aggregated shopping list end to end.

- [x] `apps.ingredients` — Ingredient model + CRUD (list, create, update, delete)
- [x] `apps.sites` — Site model + CRUD (list, create, update, delete)
- [x] `apps.recipes` — Recipe model + CRUD + RecipeIngredient HTMX inline add/remove
- [x] `apps.requisitions` — Requisition + RequisitionItem CRUD + HTMX inline add/remove + submit action
- [x] Dashboard — two-column layout: site list sidebar + per-site requisitions panel (HTMX hot-swap)
- [x] Dashboard — inline expandable requisition rows (Alpine toggle + HTMX lazy-load items + inline add/submit)
- [x] Dashboard requisition creation — site pre-filled from dashboard selection; manual and recipe-sourced paths
- [x] `Requisition.source_recipe` — FK tracking recipe provenance; items auto-populated on creation
- [x] `apps.orders` — Order create (label + select requisitions), detail with HTMX recipe/site inline
- [x] Ingredient autocomplete — replaces select dropdown; type-to-filter Alpine component, unit auto-shown on selection
- [x] `seed_ingredients` management command — 130 common food items pre-loaded
- [x] `seed_recipes` management command — parses `data/recipes.md`, seeds 240 recipes + 437 ingredients with full normalisation (herbs/spices, tinned goods, flours, sugars, garlic, etc.)
- [x] `/orders/master-list/` — on-the-fly aggregated master list across all requisitions, with draft warning banner
- [ ] `apps.orders.services.build_order_lines()` — aggregation engine (for stored orders)
- [ ] Order detail view — aggregated list with allocation breakdown
- [ ] Pantry check view — enter on-hand quantities per line
- [ ] Order finalise — compute and display final order quantities

---

## 📋 Phase 2 — Polish + Usability
- [ ] Django admin configuration for all models
- [ ] Printable / exportable order sheet (PDF or simple print CSS)
- [ ] Search/filter on ingredient catalogue
- [ ] Recipe import from structured CSV or Excel
- [ ] Basic auth (single coordinator login — no multi-user needed at this stage)

---

## 📋 Phase 3 — Deployment
- [ ] Render deployment config (`render.yaml`)
- [ ] Supabase PostgreSQL connection
- [ ] Environment variable management (`django-environ`)
- [ ] WhiteNoise for static files

---

## Known Issues / Decisions Pending
- Unit conversion: currently not supported — all quantities must be in the ingredient's canonical unit. Revisit if data capture becomes painful.
- No recipe scaling for MVP — quantities are fixed as entered.
- No multi-user / per-site login — single coordinator manages everything.

---

## Notes
_Add implementation notes, gotchas, and context here as you go._
