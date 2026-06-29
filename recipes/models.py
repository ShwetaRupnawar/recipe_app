from django.db import models


class Recipe(models.Model):

    recipe_title = models.CharField(max_length=255)

    url = models.URLField(blank=True)

    record_health = models.CharField(max_length=100, blank=True)

    vote_count = models.IntegerField(default=0)

    rating = models.FloatField(default=0)

    description = models.TextField(blank=True)

    cuisine = models.CharField(max_length=100, blank=True)

    course = models.CharField(max_length=100, blank=True)

    diet = models.CharField(max_length=100, blank=True)

    prep_time = models.CharField(max_length=50, blank=True)

    cook_time = models.CharField(max_length=50, blank=True)

    ingredients = models.TextField()

    instructions = models.TextField()

    author = models.CharField(max_length=255, blank=True)

    tags = models.TextField(blank=True)

    category = models.CharField(max_length=100, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.recipe_title