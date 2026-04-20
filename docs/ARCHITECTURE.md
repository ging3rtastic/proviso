Ok so n# Proviso — Architecture

## Data Flow Overview
```
Sites (requisition-type)  →┐
                            ├─→ Order (aggregation engine) →→ Master List + Allocations
Recipes (meal-type sites) →┘                                        ↓
                                                          Pantry Check (point-in-time)
                                                                      ↓
                                                              Final Order Quantity
```

---

## Models

### `apps.sites` — Site
Represents a physical location managed by the organisation.

| Field | Type | Notes |
|---|---|---|
| `name` | CharField | Display name |
| `site_type` | CharField choices | `home`, `pantry`, `bakery`, `other` |
| `allows_requisitions` | BooleanField | Can submit ingredient requests |
| `allows_meals` | BooleanField | Can have recipes assigned |
| `notes` | TextField blank | Optional |
| `created_at` | DateTimeField auto |  |
| `updated_at` | DateTimeField auto |  |

> A site can have both flags True — e.g. a bakery that also has ad hoc requisitions.

---

### `apps.ingredients` — Ingredient
The canonical ingredient catalogue. All quantities reference this.

| Field | Type | Notes |
|---|---|---|
| `name` | CharField unique | e.g. "Cake Flour" |
| `unit` | CharField choices | `kg`, `g`, `l`, `ml`, `cup`, `unit`, `bag` |
| `notes` | TextField blank |  |
| `created_at` | DateTimeField auto |  |
| `updated_at` | DateTimeField auto |  |

---

### `apps.recipes` — Recipe + RecipeIngredient

**Recipe**

| Field | Type | Notes |
|---|---|---|
| `name` | CharField unique | e.g. "Chicken Stew" |
| `description` | TextField blank |  |
| `created_at` | DateTimeField auto |  |
| `updated_at` | DateTimeField auto |  |

**RecipeIngredient** (through table)

| Field | Type | Notes |
|---|---|---|
| `recipe` | FK Recipe |  |
| `ingredient` | FK Ingredient |  |
| `quantity` | DecimalField | In ingredient's canonical unit |
| `notes` | CharField blank | e.g. "sifted" |

---

### `apps.requisitions` — Requisition + RequisitionItem

**Requisition** — A request batch from a site.

| Field | Type | Notes |
|---|---|---|
| `site` | FK Site |  |
| `label` | CharField blank | e.g. "Week 3 July request" |
| `status` | CharField choices | `draft`, `submitted` |
| `source_recipe` | FK Recipe null | Set when created from a recipe; items auto-populated from RecipeIngredients |
| `created_at` | DateTimeField auto |  |
| `updated_at` | DateTimeField auto |  |

**RequisitionItem**

| Field | Type | Notes |
|---|---|---|
| `requisition` | FK Requisition |  |
| `ingredient` | FK Ingredient |  |
| `quantity` | DecimalField |  |

---

### `apps.orders` — Order + OrderLine + OrderLineAllocation + PantryCheck

**Order** — A procurement event that aggregates everything.

| Field | Type | Notes |
|---|---|---|
| `label` | CharField | e.g. "July Week 3 Order" |
| `status` | CharField choices | `draft`, `pantry_check`, `finalised` |
| `created_at` | DateTimeField auto |  |
| `updated_at` | DateTimeField auto |  |

**Order ↔ Requisition** (M2M) — Which requisitions are included in this order.
**Order ↔ Recipe** (through `OrderRecipe`) — Which recipes + which site they're for.

**OrderRecipe** (through table)

| Field | Type | Notes |
|---|---|---|
| `order` | FK Order |  |
| `recipe` | FK Recipe |  |
| `site` | FK Site | Which site this recipe is being cooked at |

**OrderLine** — One line per ingredient in the aggregated list.

| Field | Type | Notes |
|---|---|---|
| `order` | FK Order |  |
| `ingredient` | FK Ingredient |  |
| `total_quantity` | DecimalField | Sum of all sources |
| `on_hand_quantity` | DecimalField default 0 | Entered during pantry check |
| `final_quantity` | DecimalField null | total - on_hand, computed at finalisation |

**OrderLineAllocation** — Traceable breakdown of where each unit is going.

| Field | Type | Notes |
|---|---|---|
| `order_line` | FK OrderLine |  |
| `quantity` | DecimalField |  |
| `source_type` | CharField choices | `requisition`, `recipe` |
| `requisition_item` | FK RequisitionItem null |  |
| `order_recipe` | FK OrderRecipe null |  |

> Exactly one of `requisition_item` or `order_recipe` will be set per allocation record.

---

## Aggregation Logic
When an order is "built":
1. For each selected requisition → loop RequisitionItems → upsert OrderLine, create allocation
2. For each selected OrderRecipe → loop RecipeIngredients → upsert OrderLine, create allocation
3. Upsert: if OrderLine for that ingredient exists, add to `total_quantity`; else create it

This runs in a service function `apps.orders.services.build_order_lines(order)` — not in the view.

---

## URL Structure
```
/sites/                  # Site list + create
/sites/<pk>/             # Site detail

/ingredients/            # Ingredient catalogue
/recipes/                # Recipe list + create
/recipes/<pk>/           # Recipe detail + ingredient management

/requisitions/                    # Requisition list
/requisitions/create/             # New manual requisition (site pre-filled via ?site=<pk>)
/requisitions/create-from-recipe/ # New recipe-based requisition (site pre-filled via ?site=<pk>)
/requisitions/<pk>/               # Requisition detail

/orders/                 # Order list
/orders/create/          # New order (select requisitions + recipes)
/orders/<pk>/            # Order detail — shows aggregated list + allocations
/orders/<pk>/pantry/     # Pantry check — enter on-hand quantities
/orders/<pk>/finalise/   # Compute final quantities
```

---

## Template Structure
```
templates/
├── base.html                   # Bootstrap 4 base, navbar, messages
├── partials/
│   └── _messages.html
├── sites/
├── ingredients/
├── recipes/
│   └── _ingredient_row_partial.html   # HTMX inline add ingredient
├── requisitions/
│   └── _item_row_partial.html
└── orders/
    ├── _order_line_partial.html
    └── _allocation_detail_partial.html
```
