document.addEventListener('DOMContentLoaded', function () {
    const searchInput = document.getElementById('search-input');
    const suggestionsBox = document.getElementById('suggestions-box');

    // Live Search Suggestions
    if (searchInput) {
        searchInput.addEventListener('input', async function () {
            const query = this.value;
            if (query.length < 2) {
                suggestionsBox.classList.add('d-none');
                return;
            }

            try {
                const response = await fetch(`/api/search/suggestions/?q=${query}`);
                const data = await response.json();

                if (data.suggestions.length > 0) {
                    suggestionsBox.innerHTML = '';
                    data.suggestions.forEach(suggestion => {
                        const item = document.createElement('a');
                        item.href = `/?q=${suggestion}`;
                        item.className = 'list-group-item list-group-item-action py-3 border-0';
                        item.innerHTML = `<i class="fas fa-search me-2 text-muted"></i> ${suggestion}`;
                        suggestionsBox.appendChild(item);
                    });
                    suggestionsBox.classList.remove('d-none');
                } else {
                    suggestionsBox.classList.add('d-none');
                }
            } catch (error) {
                console.error('Error fetching suggestions:', error);
            }
        });

        // Close suggestions on outside click
        document.addEventListener('click', (e) => {
            if (!searchInput.contains(e.target) && !suggestionsBox.contains(e.target)) {
                suggestionsBox.classList.add('d-none');
            }
        });
    }

    // AJAX Wishlist Toggle
    document.addEventListener('click', function (e) {
        const btn = e.target.closest('.toggle-wishlist-btn');
        if (btn) {
            e.preventDefault();
            const productName = btn.getAttribute('data-product-name');
            const icon = btn.querySelector('i');

            fetch(`/wishlist/toggle/${encodeURIComponent(productName)}/`, {
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            })
                .then(response => {
                    if (!response.ok) throw new Error('Network response was not ok');
                    const contentType = response.headers.get('content-type');
                    if (contentType && contentType.indexOf('application/json') !== -1) {
                        return response.json();
                    } else {
                        // Not JSON? Likely a redirect to login page
                        window.location.href = '/accounts/login/?next=' + window.location.pathname;
                        return;
                    }
                })
                .then(data => {
                    if (!data) return;
                    if (data.status === 'added') {
                        icon.classList.remove('far', 'fa-heart');
                        icon.classList.add('fas', 'fa-heart', 'text-danger');
                    } else {
                        icon.classList.remove('fas', 'text-danger', 'fa-heart');
                        icon.classList.add('far', 'fa-heart');
                    }
                })
                .catch(error => {
                    console.error('Wishlist Error:', error);
                });
        }
    });

    // AJAX "Show More" Pagination has been moved to specific page templates (e.g. category_detail.html)
    // to handle search/filter state correctly and avoid duplication.

    // Dynamic Cart Update (Client-side feedback)
    const cartButtons = document.querySelectorAll('.add-to-cart-btn, .add-to-cart-quick');
    cartButtons.forEach(btn => {
        btn.addEventListener('click', function (e) {
            // Animation effect
            this.innerHTML = '<i class="fas fa-check"></i>';
            setTimeout(() => {
                this.innerHTML = '<i class="fas fa-plus"></i>';
            }, 1000);
        });
    });
});
