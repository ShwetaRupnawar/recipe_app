from django import forms
from .models import Recipe


CUISINE_CHOICES = [
    ("", "Select Cuisine"),
    ("American", "American"),
    ("British", "British"),
    ("Caribbean", "Caribbean"),
    ("Chinese", "Chinese"),
    ("French", "French"),
    ("Greek", "Greek"),
    ("Indian", "Indian"),
    ("Italian", "Italian"),
    ("Japanese", "Japanese"),
    ("Korean", "Korean"),
    ("Mediterranean", "Mediterranean"),
    ("Mexican", "Mexican"),
    ("Middle Eastern", "Middle Eastern"),
    ("Spanish", "Spanish"),
    ("Thai", "Thai"),
    ("Vietnamese", "Vietnamese"),
    ("Other", "Other"),
]

COURSE_CHOICES = [
    ("", "Select Course"),
    ("Appetizer", "Appetizer"),
    ("Beverage", "Beverage"),
    ("Breakfast", "Breakfast"),
    ("Brunch", "Brunch"),
    ("Dessert", "Dessert"),
    ("Main Course", "Main Course"),
    ("Salad", "Salad"),
    ("Side Dish", "Side Dish"),
    ("Snack", "Snack"),
    ("Soup", "Soup"),
    ("Other", "Other"),
]

DIET_CHOICES = [
    ("", "Select Diet"),
    ("Dairy-Free", "Dairy-Free"),
    ("Gluten-Free", "Gluten-Free"),
    ("Halal", "Halal"),
    ("Keto", "Keto"),
    ("Kosher", "Kosher"),
    ("Low-Carb", "Low-Carb"),
    ("Paleo", "Paleo"),
    ("Pescatarian", "Pescatarian"),
    ("Vegan", "Vegan"),
    ("Vegetarian", "Vegetarian"),
    ("None", "None"),
    ("Other", "Other"),
]


class RecipeForm(forms.ModelForm):
    cuisine = forms.ChoiceField(choices=CUISINE_CHOICES, required=False)
    course = forms.ChoiceField(choices=COURSE_CHOICES, required=False)
    diet = forms.ChoiceField(choices=DIET_CHOICES, required=False)

    class Meta:
        model = Recipe

        exclude = [
            "owner",
            "favorites",
            "rating",
            "vote_count",
            "created_at",
            "views_count",
        ]

        widgets = {
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Describe what makes this recipe special..."}),
            "ingredients": forms.Textarea(attrs={"rows": 5, "placeholder": "List ingredients separated by a vertical bar | e.g. 2 cups flour | 1 tsp sugar | 3 eggs"}),
            "instructions": forms.Textarea(attrs={"rows": 6, "placeholder": "List cooking steps separated by a vertical bar | e.g. Preheat oven to 350F | Mix dry ingredients | Bake for 30 minutes"}),
            "tags": forms.TextInput(attrs={"placeholder": "vegan, dessert, quick, bake"}),
            "recipe_title": forms.TextInput(attrs={"placeholder": "e.g. Grandma's Chocolate Chip Cookies"}),
            "url": forms.URLInput(attrs={"placeholder": "e.g. https://youtube.com/watch?v=..."}),
            "prep_time": forms.TextInput(attrs={"placeholder": "e.g. 15 mins"}),
            "cook_time": forms.TextInput(attrs={"placeholder": "e.g. 30 mins"}),
            "category": forms.TextInput(attrs={"placeholder": "e.g. Baking, Slow Cooker"}),
            "author": forms.TextInput(attrs={"placeholder": "e.g. Chef Jane Doe"}),
            "record_health": forms.TextInput(attrs={"placeholder": "e.g. Low sodium, High protein"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            # Add Bootstrap class form-control to text inputs, URL inputs, and textareas
            if isinstance(field.widget, (forms.TextInput, forms.Textarea, forms.URLInput, forms.NumberInput)):
                existing_classes = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = f"form-control {existing_classes}".strip()
            elif isinstance(field.widget, forms.Select):
                existing_classes = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = f"form-select {existing_classes}".strip()