document.addEventListener('DOMContentLoaded', () => {
    // Grabs the CSRF token that Django puts in a hidden input whenever
    // a template includes {% csrf_token %}. Fetch requests need this
    // value in their headers, since Django blocks unsafe requests
    // that don't include it.
    function getCsrfToken() {
        const input = document.querySelector('[name=csrfmiddlewaretoken]');
        return input ? input.value : '';
    }

    const newPostForm = document.querySelector('#new-post-form');
    if (newPostForm) {
        newPostForm.addEventListener('submit', (event) => {
            event.preventDefault();
            const content = document.querySelector('#new-post-content').value;

            fetch('/posts/new', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                },
                body: JSON.stringify({ content: content })
            })
            .then(response => response.json())
            .then(() => {
                // Reloading is the simplest way to show the new post at
                // the top of the list without writing extra code to
                // insert it into the page manually.
                location.reload();
            });
        });
    }

    // Every like button on the page shares this same handler, since
    // there is no way to know in advance how many posts will be shown.
    document.querySelectorAll('.like-btn').forEach(button => {
        button.addEventListener('click', () => {
            const postId = button.dataset.postId;

            fetch(`/posts/${postId}/like`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                }
            })
            .then(response => response.json())
            .then(data => {
                const postElement = document.querySelector(`.post[data-post-id="${postId}"]`);
                postElement.querySelector('.like-count').textContent = data.likes;
                button.textContent = data.liked ? 'Unlike' : 'Like';
            });
        });
    });

    // Sends the edited content to the server and, once that succeeds,
    // swaps the textarea back for a plain paragraph showing the new
    // text. Pulled out into its own function so the edit button can
    // point to a named handler instead of an anonymous one, which
    // makes it possible to remove and replace safely.
    function saveEdit(postId, textarea, button) {
        const newContent = textarea.value;

        fetch(`/posts/${postId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken()
            },
            body: JSON.stringify({ content: newContent })
        })
        .then(response => response.json())
        .then(() => {
            const newParagraph = document.createElement('p');
            newParagraph.classList.add('post-content');
            newParagraph.textContent = newContent;
            textarea.replaceWith(newParagraph);

            button.textContent = 'Edit';

            // Once saving is done, the button should go back to
            // starting a new edit rather than saving again, so the
            // save handler is removed and the original edit handler
            // is reattached.
            button.removeEventListener('click', button._saveHandler);
            button.addEventListener('click', button._editHandler);
        });
    }

    // Turns a post's content into an editable textarea and switches
    // the button from Edit to Save. The handler references are stored
    // directly on the button element so they can be added and removed
    // cleanly each time the post switches between viewing and editing.
    function startEdit(postId, button) {
        const postElement = document.querySelector(`.post[data-post-id="${postId}"]`);
        const contentElement = postElement.querySelector('.post-content');
        const currentContent = contentElement.textContent;

        const textarea = document.createElement('textarea');
        textarea.classList.add('form-control');
        textarea.value = currentContent;
        contentElement.replaceWith(textarea);

        button.textContent = 'Save';

        const saveHandler = () => saveEdit(postId, textarea, button);
        button._saveHandler = saveHandler;

        button.removeEventListener('click', button._editHandler);
        button.addEventListener('click', saveHandler);
    }

    document.querySelectorAll('.edit-btn').forEach(button => {
        const postId = button.dataset.postId;
        const editHandler = () => startEdit(postId, button);

        // Stored on the element itself so startEdit and saveEdit can
        // find it later when switching the button back to Edit mode.
        button._editHandler = editHandler;
        button.addEventListener('click', editHandler);
    });

    const followBtn = document.querySelector('#follow-btn');
    if (followBtn) {
        followBtn.addEventListener('click', () => {
            const username = followBtn.dataset.username;

            fetch(`/users/${username}/follow`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken()
                }
            })
            .then(response => response.json())
            .then(data => {
                followBtn.textContent = data.following ? 'Unfollow' : 'Follow';
                document.querySelector('#followers-count').textContent = data.followers_count;
            });
        });
    }
});