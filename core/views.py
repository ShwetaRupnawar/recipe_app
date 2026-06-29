from django.shortcuts import render
from django.contrib import messages


# Home Page
def home(request):
    return render(request, "core/home.html")


# About Page
def about(request):
    return render(request, "core/about.html")


# Contact Page
def contact(request):

    if request.method == "POST":

        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        # Later, save this to the database or send an email

        messages.success(
            request,
            "Thank you! Your message has been sent successfully."
        )

    return render(request, "core/contact.html")