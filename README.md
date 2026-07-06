# Network

A Twitter-like social networking web application built with Django, JavaScript, HTML, and CSS. This is Project 4 for Harvard's CS50's Web Programming with Python and JavaScript.

## Distinctiveness and Complexity

This project implements a full social network where users can create posts, follow and unfollow other users, like and unlike posts, and edit their own posts, all without full page reloads for the interactive pieces.

## Features

- **New Post**: Signed in users can write and submit a new text post from the All Posts page.
- **All Posts**: Displays every post from every user, most recent first.
- **Profile Page**: Clicking a username shows that user's posts, their follower count, following count, and a Follow/Unfollow button for any other signed in user viewing the page.
- **Following**: Signed in users can view a feed containing only posts from users they follow.
- **Pagination**: Every page that lists posts shows 10 per page, with Next and Previous controls where applicable.
- **Edit Post**: Users can edit their own posts in place using JavaScript, without a page reload. Editing another user's post is blocked server side as well as in the UI.
- **Like/Unlike**: Users can toggle likes on any post using an asynchronous fetch request, updating the like count on the page immediately without reloading.

## File Structure

- `network/models.py`: Defines the custom `User` model (with a following relationship) and the `Post` model (with a many to many likes relationship).
- `network/views.py`: Contains all view logic, including the JSON API endpoints used by the front end JavaScript (new post, edit post, like/unlike, follow/unfollow).
- `network/urls.py`: URL routing for all pages and API endpoints.
- `network/admin.py`: Registers models with the Django admin panel.
- `network/static/network/index.js`: Handles all client side interactivity, including submitting new posts, toggling likes, in place post editing, and following/unfollowing, all via `fetch`.
- `network/static/network/styles.css`: All custom styling for the application.
- `network/templates/network/`: Contains `layout.html` (base template), `index.html`, `profile.html`, `following.html`, `login.html`, and `register.html`.

## How to Run

1. Install dependencies: `pip install django`
2. Apply migrations: `python manage.py migrate`
3. Run the development server: `python manage.py runserver`
4. Visit `http://127.0.0.1:8000` in your browser.

## Additional Notes

No additional Python packages beyond Django were required. No third party JavaScript libraries were used; all interactivity is implemented with vanilla JavaScript and the Fetch API.