from django.urls import path
from . import views

urlpatterns = [
    
    path("signup/", views.signup, name="signup"),
    path("signin/", views.signin, name="signin"),
    path("logout/", views.logout_user, name="logout"),
    path("forgot-password/", views.forgot_password, name="forgot_password"),
    path("profile/", views.profile, name="profile"),
    path("profile/<int:user_id>/", views.view_profile, name="view_profile"),
    path("follow/<int:user_id>/", views.toggle_follow, name="toggle_follow"),
    path("notifications/", views.notifications, name="notifications"),
]