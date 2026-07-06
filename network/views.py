import json

from django.contrib.auth import authenticate, login, logout
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt

from .models import User, Post


def paginate(request, posts, per_page=10):
    # This one helper handles pagination for every page that lists
    # posts, so the all posts, profile, and following views can all
    # reuse it instead of repeating the same logic three times.
    paginator = Paginator(posts, per_page)
    page_number = request.GET.get("page", 1)
    return paginator.get_page(page_number)


def index(request):
    posts = Post.objects.all()
    return render(request, "network/index.html", {
        "posts": paginate(request, posts),
    })


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")


@csrf_exempt
def new_post(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST request required."}, status=400)

    if not request.user.is_authenticated:
        return JsonResponse({"error": "You must be logged in to post."}, status=401)

    data = json.loads(request.body)
    content = data.get("content", "").strip()

    if not content:
        return JsonResponse({"error": "Post cannot be empty."}, status=400)

    post = Post(user=request.user, content=content)
    post.save()
    return JsonResponse({"message": "Post created successfully."}, status=201)


@csrf_exempt
def edit_post(request, post_id):
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return JsonResponse({"error": "Post not found."}, status=404)

    if request.method == "PUT":
        # Only the person who wrote the post should be able to change
        # its content, so this checks ownership before saving anything.
        if post.user != request.user:
            return JsonResponse({"error": "You can only edit your own posts."}, status=403)

        data = json.loads(request.body)
        content = data.get("content", "").strip()

        if not content:
            return JsonResponse({"error": "Post cannot be empty."}, status=400)

        post.content = content
        post.save()
        return JsonResponse({"message": "Post updated successfully."}, status=200)

    return JsonResponse({"error": "PUT request required."}, status=400)


@csrf_exempt
def like_post(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "You must be logged in."}, status=401)

    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return JsonResponse({"error": "Post not found."}, status=404)

    if request.method != "PUT":
        return JsonResponse({"error": "PUT request required."}, status=400)

    # This toggles the like instead of only ever adding one. That way
    # the front end can send a PUT request to the same route every
    # time the heart icon is clicked, whether that click is a like
    # or an unlike.
    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True

    return JsonResponse({"liked": liked, "likes": post.likes.count()})


def profile(request, username):
    try:
        profile_user = User.objects.get(username=username)
    except User.DoesNotExist:
        return HttpResponse("User not found.", status=404)

    posts = Post.objects.filter(user=profile_user)

    # Checks whether the person currently logged in already follows
    # the profile they are viewing, so the template knows whether to
    # show a Follow or Unfollow button.
    is_following = (
        request.user.is_authenticated
        and request.user.following.filter(pk=profile_user.pk).exists()
    )

    return render(request, "network/profile.html", {
        "profile_user": profile_user,
        "posts": paginate(request, posts),
        "followers_count": profile_user.followers.count(),
        "following_count": profile_user.following.count(),
        "is_following": is_following,
    })


@csrf_exempt
def follow(request, username):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "You must be logged in."}, status=401)

    try:
        target_user = User.objects.get(username=username)
    except User.DoesNotExist:
        return JsonResponse({"error": "User not found."}, status=404)

    if target_user == request.user:
        return JsonResponse({"error": "You cannot follow yourself."}, status=400)

    if request.method != "PUT":
        return JsonResponse({"error": "PUT request required."}, status=400)

    if request.user.following.filter(pk=target_user.pk).exists():
        request.user.following.remove(target_user)
        following = False
    else:
        request.user.following.add(target_user)
        following = True

    return JsonResponse({
        "following": following,
        "followers_count": target_user.followers.count(),
    })


def following(request):
    if not request.user.is_authenticated:
        return HttpResponseRedirect(reverse("login"))

    # Pulls posts only from users the logged in person follows, using
    # the reverse side of the many to many relationship that was set
    # up on the User model.
    followed_users = request.user.following.all()
    posts = Post.objects.filter(user__in=followed_users)

    return render(request, "network/following.html", {
        "posts": paginate(request, posts),
    })