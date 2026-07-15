import json

from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from recipes.models import Recipe
from .services import ask_ai
from django.urls import reverse


@require_POST
def chat(request):

    data = json.loads(request.body)

    message = data.get("message", "")
    history = data.get("history", [])

    message_lower = message.lower()

    # Remove common words
    stop_words = {
        "i","want","need","recipe","recipes","make","cook","with",
        "using","for","of","the","a","an","is","can","give","me",
        "to","and","in","my","have"
    }

    keywords = []

    for word in message_lower.split():

        word = word.strip(",.!?")

        if len(word) > 2 and word not in stop_words:
            keywords.append(word)

    query = Q()

    for word in keywords:

        query |= Q(recipe_title__icontains=word)
        query |= Q(description__icontains=word)
        query |= Q(ingredients__icontains=word)

    recipes = Recipe.objects.filter(query).distinct()[:5]

    if recipes.exists():

        return JsonResponse({

            "type": "recipes",

            "recipes": [
                {
                    "id": recipe.id,
                    "title": recipe.recipe_title,
                    "url": reverse("recipe_detail", args=[recipe.id]),
                }
                for recipe in recipes
            ]
        })

    reply = ask_ai(message, history)

    return JsonResponse({

        "type": "ai",

        "reply": reply

    })