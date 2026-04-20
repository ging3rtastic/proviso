# Proviso — Recipe Seeding

## Overview
A Django management command `python manage.py seed_recipes` that parses `data/recipes.md`
and populates the `Ingredient` and `Recipe` / `RecipeIngredient` tables.

The command must be **idempotent** — safe to run multiple times without creating duplicates.

Source file: `data/recipes.md`

> **Status:** Command implemented and tested — 240 recipes, 437 ingredients seeded successfully.

---

## Management Command Location
```
apps/recipes/management/commands/seed_recipes.py
```

---

## Parsing the Source File

### Recipe headings
Recipes are identified by `###` headings. Two formatting variants exist — handle both:
```
### Apple Cinnamon Baked Oatmeal       ← space after ###  (correct)
###Asian Slaw                          ← no space (malformed — strip and handle)
### SWEET POTATO WHITE BEAN CHILLI     ← ALL CAPS — title-case the name
### WAFFLES                            ← ALL CAPS
```
**Normalise all recipe names to Title Case before saving.**

### Ingredient lines
Each ingredient line starts with `* `. Format is generally:
```
* {quantity}{unit} {ingredient name}
* {quantity} {ingredient name}         ← count items (eggs, lemons etc.)
```

### Cross-recipe references — SKIP these lines entirely
Some recipes reference other recipes rather than listing an ingredient:
```
* add: Mashed potato
* add: Homemade Enchilada Sauce
* Add: Salsa
```
Any line starting with `* add:` or `* Add:` should be skipped — do not create an ingredient.

---

## Ingredient Normalisation Rules

### Rule 1 — Strip extra whitespace and normalise case
- Strip leading/trailing whitespace from all names
- Convert to Title Case
- Examples:
  - `fresh coriander` → `Coriander - Fresh`
  - `20g Fresh Thyme` → ingredient name: `Thyme - Fresh`
  - `100g White sugar` → `Sugar - White`

### Rule 2 — Fresh vs Dried is a DIFFERENT ingredient
Fresh and dried herbs/spices are treated as separate catalogue entries:
| Raw text | Canonical Name | Unit |
|---|---|---|
| `fresh coriander` / `coriander` (in g) | `Coriander - Fresh` | `g` |
| `ground coriander` | `Coriander - Ground` | `ml` |
| `fresh thyme` / `thyme` (in g) | `Thyme - Fresh` | `g` |
| `dried thyme` | `Thyme - Dried` | `ml` |
| `fresh parsley` | `Parsley - Fresh` | `g` |
| `fresh italian parsley` | `Parsley - Italian Fresh` | `g` |
| `dried parsley` | `Parsley - Dried` | `ml` |
| `fresh basil` | `Basil - Fresh` | `g` |
| `dried basil` | `Basil - Dried` | `ml` |
| `fresh mint` | `Mint - Fresh` | `g` |
| `fresh dill` | `Dill - Fresh` | `g` |
| `dried dill` | `Dill - Dried` | `ml` |
| `fresh rosemary` | `Rosemary - Fresh` | `g` |

### Rule 3 — Singular/plural normalisation
Always use the singular canonical form:
| Raw text | Canonical Name |
|---|---|
| `carrots` or `carrot` | `Carrots` |
| `spring onion` or `spring onions` | `Spring Onion` |
| `onions-yellow` | `Onions - Yellow` |
| `onions-red` | `Onions - Red` |
| `baby onions` | `Onions - Baby` |
| `chillis-red` | `Chilli - Red` |
| `chillis-green` | `Chilli - Green` |
| `chillis-birds eye` | `Chilli - Birds Eye` |
| `peppers-red` | `Peppers - Red` |
| `peppers-yellow` | `Peppers - Yellow` |
| `peppers-green` | `Peppers - Green` |

### Rule 4 — Colour/variety qualifier uses ` - ` separator
Any ingredient with a variant uses the pattern `Base Name - Variant`:
- `Cabbage head-purple` → `Cabbage - Purple`
- `Cabbage head-green` → `Cabbage - Green`
- `Roma tomatoes` / `roma tomatoes` → `Tomatoes - Roma`
- `cherry tomatoes` → `Tomatoes - Cherry`

### Rule 5 — Vanilla variants are the same ingredient
`vanilla extract`, `vanilla essence`, `vanilla` → all map to `Vanilla Extract`, unit `ml`

### Rule 6 — Flour types are separate ingredients
| Raw text | Canonical Name | Unit |
|---|---|---|
| `flour` / `plain flour` | `Flour - Plain` | `g` |
| `cake flour` / `Cake Flour` | `Flour - Cake` | `g` |
| `self-raising flour` | `Flour - Self-Raising` | `g` |
| `corn flour` / `corn flour (Maizena)` | `Corn Flour` | `g` |

### Rule 7 — Sugar types are separate ingredients
| Raw text | Canonical Name | Unit |
|---|---|---|
| `white sugar` / `white Sugar` | `Sugar - White` | `g` |
| `brown sugar` / `brown Sugar` | `Sugar - Brown` | `g` |
| `demerara sugar` / `Demerara sugar` | `Sugar - Demerara` | `g` |
| `castor sugar` | `Sugar - Castor` | `g` |
| `icing sugar` | `Sugar - Icing` | `g` |

### Rule 8 — Garlic is measured in heads
The source file uses a non-standard format: `2whole garlic`, `1.5whole garlic`, `0.8whole garlic`
(note: no space between number and "whole").
- Parse this as: quantity = the decimal number, unit = `head`, name = `Garlic`
- Examples: `2whole garlic` → qty: 2, unit: head | `0.8whole garlic` → qty: 0.8, unit: head

### Rule 9 — Tinned goods use `tin` as unit
Format in source: `8tins black beans`, `4tins diced tomatoes` (no space)
- Parse: quantity = number, unit = `tin`, name = the ingredient
- Canonical names:
  - `black beans` → `Beans - Black (Tinned)`
  - `chickpeas` → `Chickpeas (Tinned)`
  - `diced tomatoes` / `diced tomato` → `Tomatoes - Diced (Tinned)`
  - `whole peeled tomatoes` / `whole tomatoes` → `Tomatoes - Whole Peeled (Tinned)`
  - `coconut milk` → `Coconut Milk (Tinned)`
  - `coconut cream` → `Coconut Cream (Tinned)`
  - `light coconut milk` → `Coconut Milk - Light (Tinned)`
  - `cannellini beans` → `Beans - Cannellini (Tinned)`
  - `butter beans` / `white beans` → `Beans - Butter (Tinned)`
  - `red kidney beans` → `Beans - Red Kidney (Tinned)`
  - `baked beans` → `Beans - Baked (Tinned)`
  - `brown lentils` → `Lentils - Brown (Tinned)`
  - `pineapple pieces` → `Pineapple Pieces (Tinned)`
  - `whole kernel corn` / `corn` → `Corn - Whole Kernel (Tinned)`
  - `chakalaka` → `Chakalaka (Tinned)`

---

## Unit Mapping

| Raw unit | Canonical unit value to store |
|---|---|
| `g` | `g` |
| `kg` | `kg` |
| `ml` | `ml` |
| `l` | `l` |
| `whole` (garlic) | `head` |
| `tins` | `tin` |
| `bags` | `bag` |
| `jars` | `jar` |
| `packs` | `pack` |
| `loaves` / `loaf` | `loaf` |
| `rolls` | `unit` |
| count (eggs, lemons, avocados etc.) | `unit` |

---

## Ingredient Deduplication Logic

Before creating an ingredient, check if it already exists using **case-insensitive name match**.
```python
ingredient, created = Ingredient.objects.get_or_create(
    name__iexact=canonical_name,
    defaults={"name": canonical_name, "unit": canonical_unit}
)
```
If the ingredient exists but the unit in the file differs from the canonical unit — **do not update it**. Log a warning instead so it can be reviewed.

---

## RecipeIngredient Deduplication
If the same recipe is seeded again, delete existing `RecipeIngredient` records for that recipe and re-create them. Do not duplicate recipes — use `get_or_create` on Recipe by name (case-insensitive).

---

## Logging Output
The command should print clear progress:
```
Parsing recipes.md...
Found 120 recipes.

[1/120] Apple Cinnamon Baked Oatmeal
  + Created ingredient: Rolled Oats (g)
  + Created ingredient: Chia Seeds (g)
  ~ Found existing ingredient: Honey (g)
  ! WARNING: 'carrot' found with unit g, canonical unit is g — OK
  Created 13 RecipeIngredients.

...

Done. 120 recipes seeded. 87 new ingredients created. 142 existing ingredients reused.
```

---

## Known Edge Cases to Handle

| Raw line | Issue | Resolution |
|---|---|---|
| `* 2000g carrot` | singular vs `carrots` | normalise to `Carrots` |
| `* 1.2whole garlic` | decimal + no space | parse as 1.2 heads |
| `* 10 bags (200g)` | bag count with weight note in parens | strip parens, unit = `bag` |
| `* 8 sugar snap peas (125g)` | count with weight annotation | strip parens, unit = `unit`, name = `Sugar Snap Peas` |
| `* 3 baby corn packs (125g)` | pack with weight annotation | strip parens, unit = `pack`, name = `Baby Corn` |
| `* 9tins of white beans` | "of" in name | strip "of", name = `Beans - Butter (Tinned)` |
| `* 8tins of corn` | "of" in name | strip "of", name = `Corn - Whole Kernel (Tinned)` |
| `* 100gr brown sugar` | `gr` typo for `g` | treat as `g` |
| `* 20g Fresh parsley` | capitalised mid-word | normalise to `Parsley - Fresh` |
| `* 200g liquid beef stock Ina Paarman (25gx8)` | brand name + packaging | name = `Beef Stock - Liquid`, strip brand/packaging |
| `* 1jar lemongrass paste (110g)` | no space before jar | parse as qty=1, unit=jar |
| `* 2500g cream cheese (10 x 250g tubs)` | packaging info in parens | strip parens, name = `Cream Cheese` |
| `* 2500g smoked salmon ribbons (5x 500g)` | packaging info | strip parens, name = `Smoked Salmon` |
| `* 1 BOX WAFFLES` | all caps ingredient | normalise to `Waffles - Frozen (Box)` |
| `* 5 BOTTle MAPLE SYRUP` | all caps + typo | normalise to `Maple Syrup`, unit = `bottle` |
| `* 2000ML CREAM` | all caps unit | normalise unit to `ml` |
| `* 1 tomato paste pods` | unusual unit | unit = `pod`, name = `Tomato Paste` |
| `* 1 ginger` | no unit, just count | unit = `unit`, name = `Ginger` (but most ginger is in `g` — log warning) |
| `* 10g thyme` | no fresh/dried qualifier | default to `Thyme - Fresh` if unit is `g`, `Thyme - Dried` if unit is `ml` |
| `* 20g coriander` | no fresh/ground qualifier | default to `Coriander - Fresh` if unit is `g` |