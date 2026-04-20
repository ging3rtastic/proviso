from django.core.management import call_command
from django.core.management.base import BaseCommand

from apps.sites.models import Site


DEMO_SITES = [
    {"name": "Home Kitchen", "site_type": Site.SiteType.HOME, "allows_requisitions": True, "allows_meals": True},
    {"name": "Community Pantry", "site_type": Site.SiteType.PANTRY, "allows_requisitions": True, "allows_meals": False},
    {"name": "Bakery", "site_type": Site.SiteType.BAKERY, "allows_requisitions": True, "allows_meals": True},
    {"name": "Outreach Site", "site_type": Site.SiteType.OTHER, "allows_requisitions": True, "allows_meals": False},
]


class Command(BaseCommand):
    help = "Seeds the database with demo data (sites, ingredients, recipes)."

    def handle(self, *args, **options):
        self.stdout.write("Seeding ingredients...")
        call_command("seed_ingredients")

        self.stdout.write("Seeding recipes...")
        call_command("seed_recipes")

        self.stdout.write("Seeding demo sites...")
        created = updated = 0
        for data in DEMO_SITES:
            _, was_created = Site.objects.update_or_create(name=data["name"], defaults=data)
            if was_created:
                created += 1
            else:
                updated += 1
        self.stdout.write(f"Sites — Created {created}, Updated {updated}")

        self.stdout.write(self.style.SUCCESS("Demo seed complete."))