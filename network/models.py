from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # Users can follow other users. This is stored as a many to many
    # relationship that points back to the User model itself. Because
    # symmetrical is set to False, following someone does not
    # automatically mean they follow you back.
    following = models.ManyToManyField(
        "self", symmetrical=False, related_name="followers", blank=True
    )


class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    # Every user who has liked this post gets added here. Since it is a
    # many to many field, one post can be liked by many users, and one
    # user can like many posts.
    likes = models.ManyToManyField(User, related_name="liked_posts", blank=True)

    class Meta:
        # Newest posts should appear first everywhere posts are listed,
        # so this sets that as the default ordering for every query.
        ordering = ["-timestamp"]

    def serialize(self):
        return {
            "id": self.id,
            "user": self.user.username,
            "content": self.content,
            "timestamp": self.timestamp.strftime("%b %d %Y, %I:%M %p"),
            "likes": self.likes.count(),
        }