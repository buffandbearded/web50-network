from django.contrib import admin

from .models import User, Post

# Registering these here just makes it possible to view and edit
# users and posts through Django's built in admin panel at /admin,
# which is handy for testing without writing extra pages for it.
admin.site.register(User)
admin.site.register(Post)