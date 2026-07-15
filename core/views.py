from django.shortcuts import render
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, F
from recipes.models import Recipe, RecentlyViewed


def home(request):

    search = request.GET.get("search", "")
    cuisine = request.GET.get("cuisine", "")
    diet = request.GET.get("diet", "")
    course = request.GET.get("course", "")
    sort = request.GET.get("sort", "latest")
    feed = request.GET.get("feed", "all")
    recipes = Recipe.objects.all().order_by("-id")

    # Following Feed (Instagram-style)
    if feed == "following" and request.user.is_authenticated:
        recipes = recipes.filter(owner__in=request.user.following.all())

    # Search
    if search:
        recipes = recipes.filter(
            Q(recipe_title__icontains=search) |
            Q(description__icontains=search) |
            Q(cuisine__icontains=search) |
            Q(course__icontains=search)
        )

    # Cuisine Filter
    if cuisine:
        recipes = recipes.filter(cuisine=cuisine)

    # Diet Filter
    if diet:
        recipes = recipes.filter(diet=diet)

    # Course Filter
    if course:
        recipes = recipes.filter(course=course)
        
    # Sorting
    if sort == "latest":
        recipes = recipes.order_by("-id")

    elif sort == "oldest":
        recipes = recipes.order_by("id")

    elif sort == "rating_high":
        recipes = recipes.order_by("-rating")

    elif sort == "rating_low":
        recipes = recipes.order_by("rating")

    elif sort == "name_az":
        recipes = recipes.order_by("recipe_title")

    elif sort == "name_za":
        recipes = recipes.order_by("-recipe_title")
        
    elif sort == "trending":
        # Trending Score = Views + Favorites*5 + Comments*10 + Rating*2
        recipes = recipes.annotate(
            fav_count=Count("favorites", distinct=True),
            rev_count=Count("reviews", distinct=True)
        ).annotate(
            trending_score=F("views_count") + F("fav_count") * 5 + F("rev_count") * 10 + F("rating") * 2
        ).order_by("-trending_score")

    # Dropdown values (predefined standard options + any values in database)
    STANDARD_CUISINES = [
        "American", "British", "Caribbean", "Chinese", "French", "Greek",
        "Indian", "Italian", "Japanese", "Korean", "Mediterranean", "Mexican",
        "Middle Eastern", "Spanish", "Thai", "Vietnamese"
    ]
    STANDARD_DIETS = [
        "Dairy-Free", "Gluten-Free", "Halal", "Keto", "Kosher",
        "Low-Carb", "Paleo", "Pescatarian", "Vegan", "Vegetarian"
    ]
    STANDARD_COURSES = [
        "Appetizer", "Beverage", "Breakfast", "Brunch", "Dessert",
        "Main Course", "Salad", "Side Dish", "Snack", "Soup"
    ]

    db_cuisines = list(Recipe.objects.exclude(cuisine="").values_list("cuisine", flat=True).distinct())
    cuisines = sorted(list(set(STANDARD_CUISINES + db_cuisines)))

    db_diets = list(Recipe.objects.exclude(diet="").values_list("diet", flat=True).distinct())
    diets = sorted(list(set(STANDARD_DIETS + db_diets)))

    db_courses = list(Recipe.objects.exclude(course="").values_list("course", flat=True).distinct())
    courses = sorted(list(set(STANDARD_COURSES + db_courses)))

    # Recently Viewed (UX enhancement)
    recently_viewed = []
    if request.user.is_authenticated:
        recently_viewed_records = request.user.recently_viewed.select_related("recipe").order_by("-viewed_at")[:5]
        recently_viewed = [record.recipe for record in recently_viewed_records]

    # Pagination
    paginator = Paginator(recipes, 9)

    page_number = request.GET.get("page")

    page_obj = paginator.get_page(page_number)

    context = {
        "recipes": page_obj,
        "page_obj": page_obj,

        "search": search,
        "cuisine": cuisine,
        "diet": diet,
        "course": course,

        "cuisines": cuisines,
        "diets": diets,
        "courses": courses,
        "sort": sort,
        "feed": feed,
        "recently_viewed": recently_viewed,
    }

    return render(request, "core/home.html", context)


def about(request):
    return render(request, "core/about.html")


def contact(request):

    if request.method == "POST":

        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        messages.success(
            request,
            "Thank you! Your message has been sent successfully."
        )

    return render(request, "core/contact.html")