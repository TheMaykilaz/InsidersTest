document.addEventListener('DOMContentLoaded', function() {
    // Initialize the map
    const map = L.map('map').setView([51.505, -0.09], 13);

    // Add tile layer (OpenStreetMap)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);

    // Add markers for locations
    const markers = {};
    locationsData.forEach(location => {
        const marker = L.marker([location.latitude, location.longitude]).addTo(map)
            .bindPopup(`<b>${location.name}</b><br>${location.description.substring(0, 100)}...`);

        markers[location.id] = marker;

        marker.on('click', function() {
            showLocationDetails(location);
        });
    });

    // Fit map to show all markers
    if (locationsData.length > 0) {
        const group = new L.featureGroup(Object.values(markers));
        map.fitBounds(group.getBounds());
    }

    // Show location details
    function showLocationDetails(location) {
        document.getElementById('location-name').textContent = location.name;
        document.getElementById('location-description').textContent = location.description;

        // Display rating stars
        const ratingElement = document.getElementById('location-rating');
        ratingElement.innerHTML = '';
        const rating = location.average_rating || 0;
        for (let i = 1; i <= 5; i++) {
            const star = document.createElement('span');
            star.textContent = i <= rating ? '★' : '☆';
            ratingElement.appendChild(star);
        }

        // Show user's previous rating if authenticated
        if (userAuthenticated && location.user_rating) {
            document.getElementById('user-rating').value = location.user_rating;
        } else {
            document.getElementById('user-rating').value = 0;
        }

        document.getElementById('location-details').style.display = 'block';

        // Store current location ID
        document.getElementById('location-details').dataset.locationId = location.id;
    }

    // Handle rating submission
    if (userAuthenticated) {
        document.getElementById('submit-rating').addEventListener('click', function() {
            const locationId = document.getElementById('location-details').dataset.locationId;
            const rating = document.getElementById('user-rating').value;

            if (rating > 0 && locationId) {
                fetch(`/api/locations/${locationId}/ratings/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken'),
                    },
                    body: JSON.stringify({
                        value: parseInt(rating)
                    })
                })
                .then(response => response.json())
                .then(data => {
                    alert('Rating submitted successfully!');
                    // You might want to refresh the location data here
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('Error submitting rating');
                });
            }
        });

        // Handle review submission
        document.getElementById('submit-review').addEventListener('click', function() {
            const locationId = document.getElementById('location-details').dataset.locationId;
            const reviewText = document.getElementById('review-text').value;

            if (reviewText && locationId) {
                fetch(`/api/locations/${locationId}/reviews/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken'),
                    },
                    body: JSON.stringify({
                        text: reviewText
                    })
                })
                .then(response => response.json())
                .then(data => {
                    alert('Review submitted successfully!');
                    document.getElementById('review-text').value = '';
                    // You might want to refresh the location data here
                })
                .catch(error => {
                    console.error('Error:', error);
                    alert('Error submitting review');
                });
            }
        });
    }

    // Helper function to get CSRF token
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Search functionality
    document.getElementById('search-btn').addEventListener('click', function() {
        const searchTerm = document.getElementById('location-search').value.toLowerCase();

        locationsData.forEach(location => {
            const marker = markers[location.id];
            if (location.name.toLowerCase().includes(searchTerm) ||
                location.description.toLowerCase().includes(searchTerm)) {
                marker.addTo(map);
            } else {
                map.removeLayer(marker);
            }
        });
    });

    // Filter functionality
    document.getElementById('category-filter').addEventListener('change', function() {
        const categoryId = this.value;
        const minRating = document.getElementById('rating-filter').value;
        applyFilters(categoryId, minRating);
    });

    document.getElementById('rating-filter').addEventListener('change', function() {
        const categoryId = document.getElementById('category-filter').value;
        const minRating = this.value;
        applyFilters(categoryId, minRating);
    });

    function applyFilters(categoryId, minRating) {
        locationsData.forEach(location => {
            const marker = markers[location.id];
            const categoryMatch = !categoryId || location.categories.includes(parseInt(categoryId));
            const ratingMatch = !minRating || (location.average_rating || 0) >= parseInt(minRating);

            if (categoryMatch && ratingMatch) {
                marker.addTo(map);
            } else {
                map.removeLayer(marker);
            }
        });
    }
});