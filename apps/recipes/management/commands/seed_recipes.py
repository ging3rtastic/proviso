import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.ingredients.models import Ingredient
from apps.recipes.models import Recipe, RecipeIngredient

DATA_FILE = Path(__file__).resolve().parents[4] / "data" / "recipes.md"

# ---------------------------------------------------------------------------
# Normalisation tables
# ---------------------------------------------------------------------------

HERB_SPICE_MAP = {
    "fresh coriander": ("Coriander - Fresh", "g"),
    "coriander": ("Coriander - Fresh", "g"),           # resolved by unit below
    "ground coriander": ("Coriander - Ground", "ml"),
    "fresh thyme": ("Thyme - Fresh", "g"),
    "thyme": ("Thyme - Fresh", "g"),
    "dried thyme": ("Thyme - Dried", "ml"),
    "fresh parsley": ("Parsley - Fresh", "g"),
    "fresh italian parsley": ("Parsley - Italian Fresh", "g"),
    "italian parsley": ("Parsley - Italian Fresh", "g"),
    "dried parsley": ("Parsley - Dried", "ml"),
    "fresh basil": ("Basil - Fresh", "g"),
    "dried basil": ("Basil - Dried", "ml"),
    "fresh mint": ("Mint - Fresh", "g"),
    "fresh dill": ("Dill - Fresh", "g"),
    "dried dill": ("Dill - Dried", "ml"),
    "fresh rosemary": ("Rosemary - Fresh", "g"),
}

FLOUR_MAP = {
    "flour": ("Flour - Plain", "g"),
    "plain flour": ("Flour - Plain", "g"),
    "cake flour": ("Flour - Cake", "g"),
    "self-raising flour": ("Flour - Self-Raising", "g"),
    "self raising flour": ("Flour - Self-Raising", "g"),
    "corn flour": ("Corn Flour", "g"),
    "corn flour (maizena)": ("Corn Flour", "g"),
    "maizena": ("Corn Flour", "g"),
}

SUGAR_MAP = {
    "white sugar": ("Sugar - White", "g"),
    "brown sugar": ("Sugar - Brown", "g"),
    "demerara sugar": ("Sugar - Demerara", "g"),
    "castor sugar": ("Sugar - Castor", "g"),
    "caster sugar": ("Sugar - Castor", "g"),
    "icing sugar": ("Sugar - Icing", "g"),
}

TINNED_MAP = {
    "black beans": "Beans - Black (Tinned)",
    "chickpeas": "Chickpeas (Tinned)",
    "diced tomatoes": "Tomatoes - Diced (Tinned)",
    "diced tomato": "Tomatoes - Diced (Tinned)",
    "whole peeled tomatoes": "Tomatoes - Whole Peeled (Tinned)",
    "whole tomatoes": "Tomatoes - Whole Peeled (Tinned)",
    "coconut milk": "Coconut Milk (Tinned)",
    "coconut cream": "Coconut Cream (Tinned)",
    "light coconut milk": "Coconut Milk - Light (Tinned)",
    "cannellini beans": "Beans - Cannellini (Tinned)",
    "butter beans": "Beans - Butter (Tinned)",
    "white beans": "Beans - Butter (Tinned)",
    "red kidney beans": "Beans - Red Kidney (Tinned)",
    "baked beans": "Beans - Baked (Tinned)",
    "brown lentils": "Lentils - Brown (Tinned)",
    "pineapple pieces": "Pineapple Pieces (Tinned)",
    "whole kernel corn": "Corn - Whole Kernel (Tinned)",
    "corn": "Corn - Whole Kernel (Tinned)",
    "chakalaka": "Chakalaka (Tinned)",
}

# Simple direct overrides applied after basic normalisation
DIRECT_MAP = {
    "vanilla extract": ("Vanilla Extract", "ml"),
    "vanilla essence": ("Vanilla Extract", "ml"),
    "vanilla": ("Vanilla Extract", "ml"),
    "carrots": ("Carrots", "g"),
    "carrot": ("Carrots", "g"),
    "spring onion": ("Spring Onion", "unit"),
    "spring onions": ("Spring Onion", "unit"),
    "onions-yellow": ("Onions - Yellow", "g"),
    "onions yellow": ("Onions - Yellow", "g"),
    "yellow onion": ("Onions - Yellow", "g"),
    "yellow onions": ("Onions - Yellow", "g"),
    "onions-red": ("Onions - Red", "g"),
    "onions red": ("Onions - Red", "g"),
    "red onion": ("Onions - Red", "g"),
    "red onions": ("Onions - Red", "g"),
    "baby onions": ("Onions - Baby", "unit"),
    "onion": ("Onions - Yellow", "g"),
    "onions": ("Onions - Yellow", "g"),
    "chillis-red": ("Chilli - Red", "unit"),
    "chillis- red": ("Chilli - Red", "unit"),
    "chillis red": ("Chilli - Red", "unit"),
    "chilli red": ("Chilli - Red", "unit"),
    "red chilli": ("Chilli - Red", "unit"),
    "chilli-red": ("Chilli - Red", "unit"),
    "chillis-green": ("Chilli - Green", "unit"),
    "chilli-green": ("Chilli - Green", "unit"),
    "chillis-birds eye": ("Chilli - Birds Eye", "unit"),
    "peppers-red": ("Peppers - Red", "unit"),
    "peppers red": ("Peppers - Red", "unit"),
    "red pepper": ("Peppers - Red", "unit"),
    "peppers-yellow": ("Peppers - Yellow", "unit"),
    "peppers yellow": ("Peppers - Yellow", "unit"),
    "yellow pepper": ("Peppers - Yellow", "unit"),
    "peppers-green": ("Peppers - Green", "unit"),
    "peppers green": ("Peppers - Green", "unit"),
    "green pepper": ("Peppers - Green", "unit"),
    "cabbage head-purple": ("Cabbage - Purple", "unit"),
    "cabbage head-green": ("Cabbage - Green", "unit"),
    "cabbage head purple": ("Cabbage - Purple", "unit"),
    "cabbage head green": ("Cabbage - Green", "unit"),
    "roma tomatoes": ("Tomatoes - Roma", "unit"),
    "cherry tomatoes": ("Tomatoes - Cherry", "g"),
    "box waffles": ("Waffles - Frozen (Box)", "unit"),
    "waffles": ("Waffles - Frozen (Box)", "unit"),
    "tomato paste": ("Tomato Paste", "pod"),
    "ginger": ("Ginger", "g"),
    "sugar snap peas": ("Sugar Snap Peas", "unit"),
    "baby corn": ("Baby Corn", "pack"),
    "beef stock": ("Beef Stock - Liquid", "ml"),
    "smoked salmon": ("Smoked Salmon", "g"),
    "cream cheese": ("Cream Cheese", "g"),
    "maple syrup": ("Maple Syrup", "ml"),
}

UNIT_MAP = {
    "g": "g",
    "gr": "g",
    "kg": "kg",
    "ml": "ml",
    "l": "l",
    "whole": "head",
    "tins": "tin",
    "tin": "tin",
    "bags": "bag",
    "bag": "bag",
    "jars": "jar",
    "jar": "jar",
    "packs": "pack",
    "pack": "pack",
    "loaves": "loaf",
    "loaf": "loaf",
    "rolls": "unit",
    "roll": "unit",
    "bottles": "bottle",
    "bottle": "bottle",
    "botTle": "bottle",
    "pod": "pod",
    "pods": "pod",
}


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------

def _strip_parens(text: str) -> str:
    """Remove anything inside parentheses."""
    return re.sub(r"\s*\([^)]*\)", "", text).strip()


def _parse_line(raw: str):
    """
    Parse a single ingredient line (without the leading '* ').
    Returns (quantity: Decimal, unit: str, name_raw: str) or None to skip.
    """
    line = raw.strip()

    # Skip cross-recipe references
    if re.match(r"add\s*:", line, re.IGNORECASE):
        return None

    line = _strip_parens(line)

    # --- Garlic: "2whole garlic", "1.2whole garlic", "0.8whole garlic"
    m = re.match(r"^(\d+\.?\d*)\s*whole\s+garlic$", line, re.IGNORECASE)
    if m:
        return Decimal(m.group(1)), "head", "Garlic"

    # --- Tinned goods: "8tins black beans", "4tins diced tomatoes"
    m = re.match(r"^(\d+\.?\d*)\s*tins?\s+(?:of\s+)?(.+)$", line, re.IGNORECASE)
    if m:
        qty = Decimal(m.group(1))
        tin_name = m.group(2).strip().lower()
        canonical = TINNED_MAP.get(tin_name)
        if not canonical:
            # Try partial match
            for k, v in TINNED_MAP.items():
                if k in tin_name:
                    canonical = v
                    break
        if not canonical:
            canonical = tin_name.title()
        return qty, "tin", canonical

    # --- Bags: "10 bags (200g)" — parens already stripped
    m = re.match(r"^(\d+\.?\d*)\s*bags?\b(.*)$", line, re.IGNORECASE)
    if m:
        qty = Decimal(m.group(1))
        rest = m.group(2).strip()
        name = rest if rest else "Asparagus"
        return qty, "bag", name.title() if name else "Asparagus"

    # --- Jars: "1jar lemongrass paste"
    m = re.match(r"^(\d+\.?\d*)\s*jars?\s+(.+)$", line, re.IGNORECASE)
    if m:
        return Decimal(m.group(1)), "jar", m.group(2).strip().title()

    # --- Packs
    m = re.match(r"^(\d+\.?\d*)\s*packs?\s+(.+)$", line, re.IGNORECASE)
    if m:
        return Decimal(m.group(1)), "pack", m.group(2).strip().title()

    # --- Loaves: "2 loaves of bread"
    m = re.match(r"^(\d+\.?\d*)\s*loaves?\s+(?:of\s+)?(.+)$", line, re.IGNORECASE)
    if m:
        return Decimal(m.group(1)), "loaf", m.group(2).strip().title()

    # --- Bottles / BOTTle
    m = re.match(r"^(\d+\.?\d*)\s*bo[Tt]+le[s]?\s+(.+)$", line, re.IGNORECASE)
    if m:
        return Decimal(m.group(1)), "bottle", m.group(2).strip().title()

    # --- Standard: {qty}{unit} {name}  or  {qty} {name}
    # qty is integer or decimal; unit is optional letters immediately after qty
    m = re.match(
        r"^(\d+\.?\d*)\s*([A-Za-z]*)\s+(.+)$",
        line,
    )
    if not m:
        # Maybe just a count with no unit: "10 eggs"
        m2 = re.match(r"^(\d+\.?\d*)\s+(.+)$", line)
        if m2:
            try:
                qty = Decimal(m2.group(1))
            except InvalidOperation:
                return None
            return qty, "unit", m2.group(2).strip()
        return None

    raw_qty, raw_unit, raw_name = m.group(1), m.group(2).lower(), m.group(3).strip()

    try:
        qty = Decimal(raw_qty)
    except InvalidOperation:
        return None

    # Normalise unit
    if not raw_unit:
        unit = "unit"
    else:
        unit = UNIT_MAP.get(raw_unit, raw_unit.lower())
        if unit not in {c[0] for c in Ingredient.Unit.choices}:
            unit = "unit"

    return qty, unit, raw_name


def _normalise_name(raw_name: str, unit: str) -> tuple[str, str]:
    """
    Apply all normalisation rules.
    Returns (canonical_name, canonical_unit).
    """
    key = raw_name.lower().strip()

    # Herb/spice fresh-vs-dried
    if key in HERB_SPICE_MAP:
        name, u = HERB_SPICE_MAP[key]
        return name, u

    # Unqualified herbs: default by unit
    if key == "thyme":
        return ("Thyme - Fresh", "g") if unit == "g" else ("Thyme - Dried", "ml")
    if key == "coriander":
        return ("Coriander - Fresh", "g") if unit == "g" else ("Coriander - Ground", "ml")

    # Flour
    if key in FLOUR_MAP:
        return FLOUR_MAP[key]

    # Sugar
    if key in SUGAR_MAP:
        return SUGAR_MAP[key]

    # Direct map
    if key in DIRECT_MAP:
        name, u = DIRECT_MAP[key]
        return name, u

    # Colour/variety separator normalisation  e.g. "cabbage head-purple"
    key_clean = re.sub(r"\s*-\s*", " - ", key)

    # Title-case fallback
    return raw_name.strip().title(), unit


def _parse_recipe_block(name_raw: str, lines: list[str]) -> tuple[str, list]:
    """Return (recipe_name, [(qty, unit, canonical_name), ...])."""
    # Normalise recipe name
    name = name_raw.strip().title()

    ingredients = []
    seen: dict[str, list] = {}

    for raw in lines:
        raw = raw.strip()
        if not raw.startswith("* "):
            continue
        content = raw[2:].strip()

        parsed = _parse_line(content)
        if parsed is None:
            continue

        qty, unit, name_raw_ing = parsed

        # Brand/packaging stripping
        name_lower = name_raw_ing.lower()
        if "beef stock" in name_lower:
            name_raw_ing = "beef stock"
            unit = "ml"
        elif "smoked salmon" in name_lower:
            name_raw_ing = "smoked salmon"
        elif "cream cheese" in name_lower:
            name_raw_ing = "cream cheese"
        elif "maple syrup" in name_lower:
            unit = "bottle" if unit == "unit" else unit

        canonical_name, canonical_unit = _normalise_name(name_raw_ing, unit)

        key = canonical_name.lower()
        if key in seen:
            seen[key][0] += qty
        else:
            seen[key] = [qty, canonical_unit, canonical_name]

    for entry in seen.values():
        ingredients.append(tuple(entry))

    return name, ingredients


def _parse_file(path: Path) -> list[tuple[str, list]]:
    """Parse the full markdown file into a list of (recipe_name, ingredients)."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    recipes = []
    current_name = None
    current_lines = []

    for line in text.splitlines():
        if line.startswith("###"):
            if current_name is not None:
                recipes.append(_parse_recipe_block(current_name, current_lines))
            current_name = line.lstrip("#").strip()
            current_lines = []
        elif current_name is not None:
            current_lines.append(line)

    if current_name is not None:
        recipes.append(_parse_recipe_block(current_name, current_lines))

    return recipes


# ---------------------------------------------------------------------------
# Management command
# ---------------------------------------------------------------------------

class Command(BaseCommand):
    help = "Seed recipes and ingredients from data/recipes.md"

    def handle(self, *args, **options):
        self.stdout.write(f"Parsing {DATA_FILE}...")
        if not DATA_FILE.exists():
            self.stderr.write(self.style.ERROR(f"File not found: {DATA_FILE}"))
            return

        recipes = _parse_file(DATA_FILE)
        self.stdout.write(f"Found {len(recipes)} recipes.\n")

        total_created_ingredients = 0
        total_reused_ingredients = 0
        total_recipes = 0

        valid_units = {c[0] for c in Ingredient.Unit.choices}

        with transaction.atomic():
            for idx, (recipe_name, ingredients) in enumerate(recipes, 1):
                self.stdout.write(f"[{idx}/{len(recipes)}] {recipe_name}")

                recipe, _ = Recipe.objects.get_or_create(
                    name__iexact=recipe_name,
                    defaults={"name": recipe_name},
                )

                # Clear existing RecipeIngredients for idempotency
                recipe.recipe_ingredients.all().delete()

                ri_count = 0
                for qty, unit, canonical_name in ingredients:
                    # Warn and clamp unknown units
                    if unit not in valid_units:
                        self.stdout.write(
                            self.style.WARNING(
                                f"  ! Unknown unit '{unit}' for '{canonical_name}' — storing as 'unit'"
                            )
                        )
                        unit = "unit"

                    existing = Ingredient.objects.filter(
                        name__iexact=canonical_name
                    ).first()

                    if existing:
                        if existing.unit != unit:
                            self.stdout.write(
                                self.style.WARNING(
                                    f"  ! Unit mismatch for '{canonical_name}': "
                                    f"file says '{unit}', DB has '{existing.unit}' — keeping DB value"
                                )
                            )
                        self.stdout.write(f"  ~ Found existing ingredient: {existing.name} ({existing.unit})")
                        ingredient = existing
                        total_reused_ingredients += 1
                    else:
                        ingredient = Ingredient.objects.create(
                            name=canonical_name,
                            unit=unit,
                        )
                        self.stdout.write(
                            self.style.SUCCESS(
                                f"  + Created ingredient: {ingredient.name} ({ingredient.unit})"
                            )
                        )
                        total_created_ingredients += 1

                    RecipeIngredient.objects.create(
                        recipe=recipe,
                        ingredient=ingredient,
                        quantity=qty,
                    )
                    ri_count += 1

                self.stdout.write(f"  Created {ri_count} RecipeIngredients.")
                total_recipes += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone. {total_recipes} recipes seeded. "
                f"{total_created_ingredients} new ingredients created. "
                f"{total_reused_ingredients} existing ingredients reused."
            )
        )