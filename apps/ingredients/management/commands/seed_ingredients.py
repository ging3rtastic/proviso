from django.core.management.base import BaseCommand

from apps.ingredients.models import Ingredient

C = Ingredient.Category

INGREDIENTS = [
    # ── Flours & Grains ──────────────────────────────
    ('All-Purpose Flour',       'kg',   C.GRAINS),
    ('Bread Flour',             'kg',   C.GRAINS),
    ('Cake Flour',              'kg',   C.GRAINS),
    ('Corn Flour',              'kg',   C.GRAINS),
    ('Oats (Rolled)',           'kg',   C.GRAINS),
    ('Rice Flour',              'kg',   C.GRAINS),
    ('Rye Flour',               'kg',   C.GRAINS),
    ('Self-Raising Flour',      'kg',   C.GRAINS),
    ('Semolina',                'kg',   C.GRAINS),
    ('Whole Wheat Flour',       'kg',   C.GRAINS),
    # ── Rice & Pasta ─────────────────────────────────
    ('Basmati Rice',            'kg',   C.RICE),
    ('Brown Rice',              'kg',   C.RICE),
    ('Couscous',                'kg',   C.RICE),
    ('Pasta (Fettuccine)',      'kg',   C.RICE),
    ('Pasta (Penne)',           'kg',   C.RICE),
    ('Pasta (Spaghetti)',       'kg',   C.RICE),
    ('White Rice',              'kg',   C.RICE),
    # ── Sugars & Sweeteners ──────────────────────────
    ('Brown Sugar',             'kg',   C.SUGARS),
    ('Caster Sugar',            'kg',   C.SUGARS),
    ('Golden Syrup',            'ml',   C.SUGARS),
    ('Honey',                   'ml',   C.SUGARS),
    ('Icing Sugar',             'kg',   C.SUGARS),
    ('Maple Syrup',             'ml',   C.SUGARS),
    ('Treacle',                 'ml',   C.SUGARS),
    ('White Sugar',             'kg',   C.SUGARS),
    # ── Leavening & Baking ───────────────────────────
    ('Baking Powder',           'g',    C.BAKING),
    ('Baking Soda',             'g',    C.BAKING),
    ('Breadcrumbs (Dry)',       'g',    C.BAKING),
    ('Chocolate Chips',         'g',    C.BAKING),
    ('Cocoa Powder',            'g',    C.BAKING),
    ('Cream of Tartar',         'g',    C.BAKING),
    ('Desiccated Coconut',      'g',    C.BAKING),
    ('Ground Almonds',          'g',    C.BAKING),
    ('Instant Yeast',           'g',    C.BAKING),
    ('Vanilla Extract',         'ml',   C.BAKING),
    # ── Fats & Oils ──────────────────────────────────
    ('Butter',                  'kg',   C.FATS),
    ('Coconut Oil',             'l',    C.FATS),
    ('Lard',                    'kg',   C.FATS),
    ('Margarine',               'kg',   C.FATS),
    ('Olive Oil',               'l',    C.FATS),
    ('Vegetable Oil',           'l',    C.FATS),
    # ── Dairy ────────────────────────────────────────
    ('Buttermilk',              'l',    C.DAIRY),
    ('Cheddar Cheese',          'kg',   C.DAIRY),
    ('Condensed Milk',          'unit', C.DAIRY),
    ('Cream Cheese',            'g',    C.DAIRY),
    ('Feta Cheese',             'g',    C.DAIRY),
    ('Full Cream Milk',         'l',    C.DAIRY),
    ('Heavy Cream',             'l',    C.DAIRY),
    ('Milk',                    'l',    C.DAIRY),
    ('Mozzarella',              'kg',   C.DAIRY),
    ('Parmesan',                'g',    C.DAIRY),
    ('Sour Cream',              'l',    C.DAIRY),
    ('Yoghurt',                 'l',    C.DAIRY),
    # ── Eggs ─────────────────────────────────────────
    ('Eggs',                    'unit', C.EGGS),
    # ── Proteins ─────────────────────────────────────
    ('Bacon',                   'kg',   C.PROTEINS),
    ('Beef Mince',              'kg',   C.PROTEINS),
    ('Beef Steak',              'kg',   C.PROTEINS),
    ('Chicken Breast',          'kg',   C.PROTEINS),
    ('Chicken (Canned)',        'unit', C.PROTEINS),
    ('Chicken Mince',           'kg',   C.PROTEINS),
    ('Chicken Thigh',           'kg',   C.PROTEINS),
    ('Ham',                     'kg',   C.PROTEINS),
    ('Pork Mince',              'kg',   C.PROTEINS),
    ('Pork Sausages',           'kg',   C.PROTEINS),
    ('Sardines (Canned)',       'unit', C.PROTEINS),
    ('Tuna (Canned)',           'unit', C.PROTEINS),
    # ── Vegetables ───────────────────────────────────
    ('Broccoli',                'kg',   C.VEG),
    ('Cabbage',                 'kg',   C.VEG),
    ('Capsicum',                'kg',   C.VEG),
    ('Carrot',                  'kg',   C.VEG),
    ('Cauliflower',             'kg',   C.VEG),
    ('Celery',                  'kg',   C.VEG),
    ('Chickpeas (Canned)',      'unit', C.VEG),
    ('Corn (Canned)',           'unit', C.VEG),
    ('Garlic',                  'unit', C.VEG),
    ('Kidney Beans (Canned)',   'unit', C.VEG),
    ('Lentils (Canned)',        'unit', C.VEG),
    ('Lettuce',                 'unit', C.VEG),
    ('Mushrooms',               'kg',   C.VEG),
    ('Onion',                   'kg',   C.VEG),
    ('Potato',                  'kg',   C.VEG),
    ('Pumpkin',                 'kg',   C.VEG),
    ('Spinach',                 'kg',   C.VEG),
    ('Sweet Potato',            'kg',   C.VEG),
    ('Tomato',                  'kg',   C.VEG),
    ('Tomato (Canned, Diced)',  'unit', C.VEG),
    ('Tomato (Canned, Whole)',  'unit', C.VEG),
    ('Zucchini',                'kg',   C.VEG),
    # ── Fruits ───────────────────────────────────────
    ('Apple',                   'kg',   C.FRUITS),
    ('Banana',                  'kg',   C.FRUITS),
    ('Lemon',                   'unit', C.FRUITS),
    ('Mixed Berries (Frozen)',  'kg',   C.FRUITS),
    ('Orange',                  'kg',   C.FRUITS),
    ('Raisins',                 'kg',   C.FRUITS),
    # ── Nuts & Seeds ─────────────────────────────────
    ('Almonds',                 'g',    C.NUTS),
    ('Cashews',                 'g',    C.NUTS),
    ('Chia Seeds',              'g',    C.NUTS),
    ('Peanuts',                 'g',    C.NUTS),
    ('Pumpkin Seeds',           'g',    C.NUTS),
    ('Sesame Seeds',            'g',    C.NUTS),
    ('Sunflower Seeds',         'g',    C.NUTS),
    ('Walnuts',                 'g',    C.NUTS),
    # ── Sauces & Condiments ──────────────────────────
    ('Apple Cider Vinegar',     'ml',   C.SAUCES),
    ('Coconut Cream (Canned)',  'unit', C.SAUCES),
    ('Soy Sauce',               'ml',   C.SAUCES),
    ('Stock (Beef)',            'l',    C.SAUCES),
    ('Stock (Chicken)',         'l',    C.SAUCES),
    ('Stock (Vegetable)',       'l',    C.SAUCES),
    ('Tomato Paste',            'unit', C.SAUCES),
    ('Tomato Sauce',            'l',    C.SAUCES),
    ('White Vinegar',           'ml',   C.SAUCES),
    ('Worcestershire Sauce',    'ml',   C.SAUCES),
    # ── Spices & Herbs ───────────────────────────────
    ('Basil (Dried)',           'g',    C.SPICES),
    ('Black Pepper',            'g',    C.SPICES),
    ('Chilli Flakes',           'g',    C.SPICES),
    ('Cinnamon (Ground)',       'g',    C.SPICES),
    ('Cumin (Ground)',          'g',    C.SPICES),
    ('Curry Powder',            'g',    C.SPICES),
    ('Garlic Powder',           'g',    C.SPICES),
    ('Mixed Herbs',             'g',    C.SPICES),
    ('Nutmeg (Ground)',         'g',    C.SPICES),
    ('Onion Powder',            'g',    C.SPICES),
    ('Oregano (Dried)',         'g',    C.SPICES),
    ('Paprika',                 'g',    C.SPICES),
    ('Rosemary (Dried)',        'g',    C.SPICES),
    ('Salt',                    'g',    C.SPICES),
    ('Smoked Paprika',          'g',    C.SPICES),
    ('Thyme (Dried)',           'g',    C.SPICES),
    ('Turmeric (Ground)',       'g',    C.SPICES),
    ('White Pepper',            'g',    C.SPICES),
]


class Command(BaseCommand):
    help = 'Seed the ingredient catalogue with common food items.'

    def handle(self, *args, **options):
        created = 0
        updated = 0
        for name, unit, category in INGREDIENTS:
            _, was_created = Ingredient.objects.update_or_create(
                name=name,
                defaults={'unit': unit, 'category': category},
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(self.style.SUCCESS(
            f'Done — {created} created, {updated} updated.'
        ))
