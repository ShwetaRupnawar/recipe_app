from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Recipe, Review, RecentlyViewed, Collection
from .forms import RecipeForm
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json
from .utils import format_recipe_steps


def recipe_detail(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    # Increment views count
    recipe.views_count += 1
    recipe.save(update_fields=["views_count"])

    # Track recently viewed
    if request.user.is_authenticated:
        RecentlyViewed.objects.update_or_create(
            user=request.user,
            recipe=recipe
        )

    # Split ingredients into a list
    ingredients = recipe.ingredients.split("|")

    # Split instructions into steps
    instructions = format_recipe_steps(recipe.instructions)
    

    context = {
    "recipe": recipe,
    "steps": instructions,
    }


    # Fetch reviews
    reviews = recipe.reviews.all().order_by("-created_at")

    # Check if current user has already reviewed
    user_review = None
    if request.user.is_authenticated:
        user_review = reviews.filter(user=request.user).first()

    # User collections (Pinterest-style boards)
    user_collections = []
    recipe_collection_ids = []
    if request.user.is_authenticated:
        user_collections = request.user.collections.all()
        # Find which collections this recipe belongs to
        recipe_collection_ids = list(recipe.collections.filter(user=request.user).values_list("id", flat=True))

    context = {
        "recipe": recipe,
        "ingredients": ingredients,
        "instructions": instructions,
        "reviews": reviews,
        "user_review": user_review,
        "user_collections": user_collections,
        "recipe_collection_ids": recipe_collection_ids,
    }

    return render(request, "recipes/recipe_detail.html", context)


@login_required
def add_review(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    if request.method == "POST":
        rating = request.POST.get("rating")
        comment = request.POST.get("comment", "").strip()

        if rating:
            try:
                rating = int(rating)
                if 1 <= rating <= 5:
                    Review.objects.update_or_create(
                        recipe=recipe,
                        user=request.user,
                        defaults={"rating": rating, "comment": comment}
                    )
                    # Trigger notification for owner
                    if recipe.owner and recipe.owner != request.user:
                        from user.models import Notification
                        Notification.objects.create(
                            recipient=recipe.owner,
                            sender=request.user,
                            notification_type="comment",
                            recipe=recipe
                        )
                    messages.success(request, "Review submitted successfully!")
                else:
                    messages.error(request, "Rating must be between 1 and 5.")
            except ValueError:
                messages.error(request, "Invalid rating value.")
        else:
            messages.error(request, "Rating is required.")

    return redirect("recipe_detail", recipe_id=recipe.id)


@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    recipe_id = review.recipe.id
    review.delete()
    messages.success(request, "Review deleted successfully.")
    return redirect("recipe_detail", recipe_id=recipe_id)

@login_required
def add_recipe(request):

    if request.method == "POST":

        form = RecipeForm(request.POST)

        if form.is_valid():

            recipe = form.save(commit=False)
            recipe.owner = request.user
            recipe.save()

            return redirect("recipe_detail", recipe_id=recipe.id)

    else:

        form = RecipeForm()

    context = {
        "form": form,
    }

    return render(request, "recipes/add_recipe.html", context)
@login_required
def edit_recipe(request, recipe_id):

    recipe = get_object_or_404(Recipe, id=recipe_id,owner=request.user,)

    if request.method == "POST":

        form = RecipeForm(request.POST, instance=recipe)

        if form.is_valid():

           recipe = form.save(commit=False)
           recipe.owner = request.user
           recipe.save()

           return redirect("recipe_detail", recipe_id=recipe.id)

    else:

        form = RecipeForm(instance=recipe)

    context = {
        "form": form,
        "recipe": recipe,
    }

    return render(request, "recipes/edit_recipe.html", context)
@login_required

def delete_recipe(request, recipe_id):

    recipe = get_object_or_404(Recipe, id=recipe_id,owner=request.user,)

    if request.method == "POST":

        recipe.delete()

        return redirect("home")

    return render(
        request,
        "recipes/delete_recipe.html",
        {"recipe": recipe},
    )
    
@login_required
def my_recipes(request):

    recipes = Recipe.objects.filter(
        owner=request.user
    ).order_by("-id")

    context = {
        "recipes": recipes,
    }

    return render(
        request,
        "recipes/my_recipes.html",
        context,
    )
@login_required
def toggle_favorite(request, recipe_id):

    recipe = get_object_or_404(Recipe, id=recipe_id)

    if request.user in recipe.favorites.all():
        recipe.favorites.remove(request.user)
    else:
        recipe.favorites.add(request.user)
        if recipe.owner and recipe.owner != request.user:
            from user.models import Notification
            Notification.objects.create(
                recipient=recipe.owner,
                sender=request.user,
                notification_type="like",
                recipe=recipe
            )

    return redirect("recipe_detail", recipe_id=recipe.id)

@login_required
def favorite_recipes(request):
    recipes = request.user.favorite_recipes.all().order_by("-id")

    return render(
        request,
        "recipes/favorite_recipes.html",
        {"recipes": recipes},
    )


@login_required
def create_collection(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        description = request.POST.get("description", "").strip()
        if name:
            try:
                Collection.objects.create(
                    user=request.user,
                    name=name,
                    description=description
                )
                messages.success(request, f"Collection '{name}' created successfully!")
            except Exception:
                messages.error(request, f"A collection named '{name}' already exists.")
        else:
            messages.error(request, "Collection name is required.")
    return redirect("profile")


@login_required
def view_collection(request, collection_id):
    collection = get_object_or_404(Collection, id=collection_id, user=request.user)
    recipes = collection.recipes.all().order_by("-id")
    return render(request, "recipes/view_collection.html", {
        "collection": collection,
        "recipes": recipes
    })


@login_required
def delete_collection(request, collection_id):
    collection = get_object_or_404(Collection, id=collection_id, user=request.user)
    name = collection.name
    collection.delete()
    messages.success(request, f"Collection '{name}' deleted successfully.")
    return redirect("profile")


@login_required
def toggle_recipe_collection(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    if request.method == "POST":
        collection_ids = request.POST.getlist("collections")
        user_collections = request.user.collections.all()
        for col in user_collections:
            if str(col.id) in collection_ids:
                col.recipes.add(recipe)
            else:
                col.recipes.remove(recipe)
        messages.success(request, "Collections updated for this recipe.")
    return redirect("recipe_detail", recipe_id=recipe.id)

@require_POST
def recipe_assistant(request):

    data = json.loads(request.body)

    message = data.get("message", "").lower()

    recipes = Recipe.objects.filter(
        Q(recipe_title__icontains=message) |
        Q(description__icontains=message) |
        Q(cuisine__icontains=message) |
        Q(course__icontains=message) |
        Q(diet__icontains=message) |
        Q(ingredients__icontains=message)
    )[:5]

    if recipes.exists():

        result = []

        for recipe in recipes:

            result.append({
                "title": recipe.recipe_title,
                "id": recipe.id,
            })

        return JsonResponse({
            "type": "recipes",
            "recipes": result
        })

    return JsonResponse({
        "type": "text",
        "reply": "Sorry, I couldn't find any matching recipe."
    })