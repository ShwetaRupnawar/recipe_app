import csv
from pathlib import Path

from django.core.management.base import BaseCommand
from recipes.models import Recipe


class Command(BaseCommand):

    help = "Import recipes from food_receipes.csv"

    def handle(self, *args, **kwargs):

        csv_path = (
            Path(__file__).resolve().parents[4]
            / "dataset"
            / "food_recipes.csv"
        )

        with open(csv_path, "r", encoding="utf-8") as file:

            reader = csv.DictReader(file)

            imported = 0
            skipped = 0

            for row in reader:

                title = row["recipe_title"].strip()

                # Skip duplicate recipes
                if Recipe.objects.filter(recipe_title=title).exists():
                    skipped += 1
                    continue

                Recipe.objects.create(
                    recipe_title=title,
                    url=row["url"],
                    record_health=row["record_health"],
                    vote_count=int(row["vote_count"] or 0),
                    rating=float(row["rating"] or 0),
                    description=row["description"],
                    cuisine=row["cuisine"],
                    course=row["course"],
                    diet=row["diet"],
                    prep_time=row["prep_time"],
                    cook_time=row["cook_time"],
                    ingredients=row["ingredients"],
                    instructions=row["instructions"],
                    author=row["author"],
                    tags=row["tags"],
                    category=row["category"],
                )

                imported += 1

        print(f"Imported: {imported}")
        print(f"Skipped: {skipped}")