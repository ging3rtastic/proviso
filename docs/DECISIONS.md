# Proviso — Decisions

Architecture decisions log. Check here before proposing changes to core patterns.
Add new entries at the top with date.

---

## ADR-007 — Recipe-sourced requisitions copy ingredients at creation time
**Date:** 2026-04  
**Decision:** When a requisition is created from a recipe, `RecipeIngredient` rows are copied into `RequisitionItem` rows immediately. `Requisition.source_recipe` stores the FK for provenance only.  
**Reason:** Consistent with ADR-004 — allocations are point-in-time snapshots. If the recipe changes later the requisition must reflect what was ordered, not the current recipe state.  
**Consequence:** Changes to a recipe after requisition creation do not propagate. Re-create the requisition if the recipe changes before order build.

---

## ADR-006 — Tailwind CSS + DaisyUI over Bootstrap 4
**Date:** 2026-04  
**Decision:** Use Tailwind CSS with DaisyUI component library, installed via standalone Tailwind CLI (no Node).  
**Reason:** Consistent with developer's PropertyPro stack. DaisyUI provides semantic component classes (btn, card, modal, table) that keep templates readable without sacrificing Tailwind's utility flexibility. Standalone CLI avoids Node.js as a build dependency.  
**Consequence:** `crispy-tailwind` replaces `crispy-bootstrap4`. Base template loads `output.css` (compiled). Run Tailwind CLI watcher in parallel with `runserver` during development.

---

## ADR-005 — Point-in-time pantry check, no persistent stock
**Date:** 2026-04  
**Decision:** No ongoing inventory state. Stock is entered once per order at check time.  
**Reason:** Too much operational overhead for site workers to maintain continuous stock levels. Accuracy degrades fast. A snapshot at order time is good enough.  
**Consequence:** `on_hand_quantity` lives on `OrderLine`, not on a separate stock model.

---

## ADR-004 — Allocation records per source, not computed on the fly
**Date:** 2026-04  
**Decision:** Store `OrderLineAllocation` records explicitly rather than deriving them from requisitions/recipes at render time.  
**Reason:** Orders are a point-in-time snapshot. If a recipe changes after an order is built, the allocation should reflect what was ordered, not what the recipe says now.  
**Consequence:** Build step must be re-run if requisitions/recipes change before finalisation.

---

## ADR-003 — Aggregation logic lives in a service function, not a view
**Date:** 2026-04  
**Decision:** `apps.orders.services.build_order_lines(order)` handles all aggregation.  
**Reason:** Keeps views thin. Logic is testable in isolation. Can be called from management commands or admin if needed.

---

## ADR-002 — Ingredients have a canonical unit, quantities stored in that unit
**Date:** 2026-04  
**Decision:** Each Ingredient has one unit. All quantities (recipe, requisition, order line) are stored in that unit.  
**Reason:** Aggregation only works cleanly if units are consistent. No unit conversion layer needed at MVP.  
**Consequence:** When capturing recipes/requisitions, the UI must show the ingredient's unit so the user enters the right thing.

---

## ADR-001 — No DRF, no React, HTMX + Alpine.js + Tailwind + DaisyUI
**Date:** 2026-04  
**Decision:** Full Django server-rendered views with HTMX for dynamic interactions. Tailwind CSS + DaisyUI for styling (superseded Bootstrap 4 per ADR-006).  
**Reason:** Developer is highly productive in this stack. App is coordinator-facing (single power user), not a high-scale public API. Complexity budget should go into the domain logic, not the frontend architecture.