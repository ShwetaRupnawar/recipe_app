from django.contrib import admin
from .models import Recipe


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):

    list_display = (
        "recipe_title",
        "cuisine",
        "course",
        "diet",
        "rating",
    )

    search_fields = (
        "recipe_title",
        "ingredients",
        "cuisine",
    )

    list_filter = (
        "cuisine",
        "diet",
        "course",
    )