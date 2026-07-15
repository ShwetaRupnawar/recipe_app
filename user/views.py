from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import User, Notification
from .forms import UserProfileForm


# ------------------ SIGNUP ------------------

def signup(request):

    if request.method == "POST":

        full_name = request.POST.get("full_name")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("signup")

        User.objects.create_user(
            first_name=full_name,
            email=email,
            password=password
        )

        messages.success(request, "Account created successfully!")
        return redirect("signin")

    return render(request, "user/signup.html")


# ------------------ SIGNIN ------------------

def signin(request):

    if request.method == "POST":

        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(
            request,
            email=email,
            password=password
        )

        if user is not None:
            login(request, user)
            messages.success(request, "Login successful!")
            return redirect("home")      # or home page

        messages.error(request, "Invalid email or password.")

    return render(request, "user/signin.html")


# ------------------ LOGOUT ------------------

@login_required
def logout_user(request):

    logout(request)
    messages.success(request, "Logged out successfully.")

    return redirect("signin")


# ------------------ PROFILE ------------------

@login_required
def profile(request):
    user = request.user
    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("profile")
    else:
        form = UserProfileForm(instance=user)

    uploaded_recipes = user.recipes.all().order_by("-id")
    favorite_recipes = user.favorite_recipes.all().order_by("-id")
    collections = user.collections.all().order_by("-id")

    context = {
        "profile_user": user,
        "form": form,
        "uploaded_recipes": uploaded_recipes,
        "favorite_recipes": favorite_recipes,
        "followers": user.followers.all(),
        "following": user.following.all(),
        "collections": collections,
    }
    return render(request, "user/profile.html", context)


def view_profile(request, user_id):
    if request.user.is_authenticated and request.user.id == user_id:
        return redirect("profile")

    user = get_object_or_404(User, id=user_id)
    uploaded_recipes = user.recipes.all().order_by("-id")
    favorite_recipes = user.favorite_recipes.all().order_by("-id")
    collections = user.collections.all().order_by("-id")

    is_following = False
    if request.user.is_authenticated:
        is_following = request.user.following.filter(id=user_id).exists()

    context = {
        "profile_user": user,
        "uploaded_recipes": uploaded_recipes,
        "favorite_recipes": favorite_recipes,
        "followers": user.followers.all(),
        "following": user.following.all(),
        "is_following": is_following,
        "collections": collections,
    }
    return render(request, "user/view_profile.html", context)


@login_required
def toggle_follow(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        messages.error(request, "You cannot follow yourself.")
        return redirect("profile")

    if request.user.following.filter(id=user_id).exists():
        request.user.following.remove(target_user)
        messages.success(request, f"You have unfollowed {target_user.first_name or target_user.email}.")
    else:
        request.user.following.add(target_user)
        Notification.objects.create(
            recipient=target_user,
            sender=request.user,
            notification_type="follow"
        )
        messages.success(request, f"You are now following {target_user.first_name or target_user.email}.")

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect("view_profile", user_id=user_id)


@login_required
def notifications(request):
    user_notifications = request.user.notifications.all()
    unread = user_notifications.filter(is_read=False)
    unread.update(is_read=True)
    return render(request, "user/notifications.html", {
        "notifications": user_notifications
    })



# ------------------ FORGOT PASSWORD ------------------

def forgot_password(request):

    if request.method == "POST":

        email = request.POST.get("email")

        if User.objects.filter(email=email).exists():
            messages.success(
                request,
                "Password reset link has been sent (implement later)."
            )
        else:
            messages.error(request, "Email not registered.")

    return render(request, "user/forgot_password.html")