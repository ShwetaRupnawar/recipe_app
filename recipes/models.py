from django.db import models
from django.conf import settings



class Recipe(models.Model):
    owner = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name="recipes",
    null=True,
    blank=True,
)
    favorites = models.ManyToManyField(
        "user.User",
        related_name="favorite_recipes",
        blank=True
    )

    recipe_title = models.CharField(max_length=255)

    url = models.URLField(blank=True)

    record_health = models.CharField(max_length=100, blank=True)

    vote_count = models.IntegerField(default=0)

    rating = models.FloatField(default=0)

    views_count = models.IntegerField(default=0)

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

    @property
    def clean_cuisine(self):
        if not self.cuisine:
            return "General"
        # If it contains slashes, split it and take the last non-empty segment
        if '/' in self.cuisine:
            parts = [p.strip() for p in self.cuisine.split('/') if p.strip()]
            if not parts:
                return "General"
            last_part = parts[-1]
            if last_part.endswith(" Recipes"):
                last_part = last_part[:-8]
            return last_part
        return self.cuisine

    def update_rating(self):
        from django.db.models import Avg
        reviews = self.reviews.all()
        count = reviews.count()
        if count > 0:
            avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
            self.rating = round(avg_rating, 2)
            self.vote_count = count
        else:
            self.rating = 0
            self.vote_count = 0
        self.save(update_fields=['rating', 'vote_count'])


class Review(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    rating = models.IntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('recipe', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} - {self.recipe.recipe_title} - {self.rating}"


class RecentlyViewed(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recently_viewed"
    )
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-viewed_at"]
        unique_together = ("user", "recipe")

    def __str__(self):
        return f"{self.user.email} viewed {self.recipe.recipe_title}"


class Collection(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="collections"
    )
    recipes = models.ManyToManyField(
        Recipe,
        related_name="collections",
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("user", "name")

    def __str__(self):
        return f"{self.name} by {self.user.email}"


from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

@receiver(post_save, sender=Review)
@receiver(post_delete, sender=Review)
def update_recipe_rating_on_change(sender, instance, **kwargs):
    instance.recipe.update_rating()