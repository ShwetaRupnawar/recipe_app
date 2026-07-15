from django.urls import path
from . import views

urlpatterns = [
    path("<int:recipe_id>/", views.recipe_detail, name="recipe_detail"),
    path("add/", views.add_recipe, name="add_recipe"),
    path("<int:recipe_id>/edit/", views.edit_recipe, name="edit_recipe"),
    path("<int:recipe_id>/delete/", views.delete_recipe, name="delete_recipe"),
    path("my-recipes/",views.my_recipes,name="my_recipes"),
    path("favorite/<int:recipe_id>/",views.toggle_favorite,name="toggle_favorite"),
    path("favorites/",views.favorite_recipes,name="favorite_recipes"),
    path("<int:recipe_id>/review/", views.add_review, name="add_review"),
    path("review/<int:review_id>/delete/", views.delete_review, name="delete_review"),
    path("collections/create/", views.create_collection, name="create_collection"),
    path("collections/<int:collection_id>/", views.view_collection, name="view_collection"),
    path("collections/<int:collection_id>/delete/", views.delete_collection, name="delete_collection"),
    path("collections/toggle-recipe/<int:recipe_id>/", views.toggle_recipe_collection, name="toggle_recipe_collection"),
    path("assistant/", views.recipe_assistant, name="recipe_assistant"),
]