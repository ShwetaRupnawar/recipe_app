import csv
from pathlib import Path

from django.core.management.base import BaseCommand
from recipes.models import Recipe


class Command(BaseCommand):

    help = "Import recipes from recipes.csv"

    def handle(self, *args, **kwargs):

        csv_path = (
            Path(__file__).resolve().parents[4]
            / "dataset"
            / "recipes.csv"
        )

        with open(csv_path, "r", encoding="utf-8") as file:

            reader = csv.DictReader(file)

            imported = 0
            skipped = 0

            for row in reader:

                title = row["recipe_name"].strip()

                if Recipe.objects.filter(recipe_title=title).exists():
                    skipped += 1
                    continue

                Recipe.objects.create(

                    recipe_title=title,

                    url=row.get("url", ""),

                    rating=float(row.get("rating") or 0),

                    prep_time=row.get("prep_time", ""),

                    cook_time=row.get("cook_time", ""),

                    ingredients=row.get("ingredients", ""),

                    instructions=row.get("directions", ""),

                    cuisine=row.get("cuisine_path", ""),

                    description=f"""
Total Time: {row.get('total_time','')}

Servings: {row.get('servings','')}

Yield: {row.get('yield','')}

Nutrition:
{row.get('nutrition','')}
""",

                    # Fields not present in new dataset
                    record_health=0,
                    vote_count=0,
                    course="",
                    diet="",
                    author="",
                    tags="",
                    category="",
                )

                imported += 1

        self.stdout.write(self.style.SUCCESS(f"Imported: {imported}"))
        self.stdout.write(self.style.WARNING(f"Skipped: {skipped}"))