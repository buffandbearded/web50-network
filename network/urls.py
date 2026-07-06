from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),

    # Pages
    path("following", views.following, name="following"),
    path("profile/<str:username>", views.profile, name="profile"),

    # API routes, used by the JavaScript in index.js
    path("posts/new", views.new_post, name="new_post"),
    path("posts/<int:post_id>", views.edit_post, name="edit_post"),
    path("posts/<int:post_id>/like", views.like_post, name="like_post"),
    path("users/<str:username>/follow", views.follow, name="follow"),
]