from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import User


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
            return redirect("profile")      # or home page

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

    return render(request, "user/profile.html")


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