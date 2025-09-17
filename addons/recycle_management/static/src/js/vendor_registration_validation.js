function handleSubmit(event) {
    event.preventDefault();

    const form = document.getElementById('form');
    const formMessage = document.getElementById('form_message');
    formMessage.innerHTML = ''; // Clear previous messages

    const formData = new FormData(form);

    fetch('/website/vendor-registration', {
        method: 'POST',
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
        },
        body: formData,
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not OK');
        }
        return response.json();
    })
    .then(data => {
        if (data.status === 'success') {
            window.location.href = data.redirect_url;
        } else {
            // Show error message inline
            formMessage.innerHTML = `<div class="alert alert-danger">${data.message}</div>`;
        }
    })
    .catch(error => {
        console.error('Error:', error);
        formMessage.innerHTML = '<div class="alert alert-danger">Unexpected error. Please try again later.</div>';
    });

    return false;
}

// Attach handler to your form submit event
document.getElementById('form').addEventListener('submit', handleSubmit);
