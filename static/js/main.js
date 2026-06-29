// ============================================================
// TOUR RECOMMENDER - MAIN JAVASCRIPT
// Features: Theme Toggle, Animations, Interactions
// ============================================================

document.addEventListener('DOMContentLoaded', function() {
    // Initialize theme
    initTheme();

    // Initialize animations
    initAnimations();

    // Initialize mobile menu
    initMobileMenu();

    // Initialize search functionality
    initSearch();

    // Initialize star ratings
    initStarRatings();

    // Initialize filter functionality
    initFilters();
});

// ============================================================
// THEME TOGGLE
// ============================================================

function initTheme() {
    const themeToggle = document.getElementById('themeToggle');
    const savedTheme = localStorage.getItem('theme') || 'light';

    document.documentElement.setAttribute('data-theme', savedTheme);

    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
        });
    }
}

// ============================================================
// ANIMATIONS
// ============================================================

function initAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                entry.target.style.opacity = '1';
            }
        });
    }, observerOptions);

    document.querySelectorAll('.card, .feature-card, .stat-card, .review-card').forEach(el => {
        el.style.opacity = '0';
        observer.observe(el);
    });
}

// ============================================================
// MOBILE MENU
// ============================================================

function initMobileMenu() {
    const mobileMenuBtn = document.getElementById('mobileMenuBtn');
    const navbarLinks = document.querySelector('.navbar-links');

    if (mobileMenuBtn && navbarLinks) {
        mobileMenuBtn.addEventListener('click', function() {
            navbarLinks.classList.toggle('active');
        });
    }
}

// ============================================================
// SEARCH
// ============================================================

function initSearch() {
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');

    if (searchInput && searchBtn) {
        searchBtn.addEventListener('click', performSearch);
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
    }
}

function performSearch() {
    const searchInput = document.getElementById('searchInput');
    const query = searchInput.value.trim();

    if (query) {
        window.location.href = '/places?search=' + encodeURIComponent(query);
    }
}

// ============================================================
// STAR RATINGS
// ============================================================

function initStarRatings() {
    const ratingContainers = document.querySelectorAll('.rating-stars');

    ratingContainers.forEach(container => {
        const inputs = container.querySelectorAll('input[type="radio"]');
        const labels = container.querySelectorAll('label');

        labels.forEach((label, index) => {
            label.addEventListener('mouseenter', function() {
                highlightStars(container, index + 1);
            });
        });

        container.addEventListener('mouseleave', function() {
            const checkedInput = container.querySelector('input[type="radio"]:checked');
            if (checkedInput) {
                highlightStars(container, parseInt(checkedInput.value));
            } else {
                resetStars(container);
            }
        });

        inputs.forEach(input => {
            input.addEventListener('change', function() {
                highlightStars(container, parseInt(this.value));
            });
        });
    });
}

function highlightStars(container, count) {
    const labels = container.querySelectorAll('label');
    labels.forEach((label, index) => {
        if (index < count) {
            label.style.color = '#f59e0b';
        } else {
            label.style.color = '#d1d5db';
        }
    });
}

function resetStars(container) {
    const labels = container.querySelectorAll('label');
    labels.forEach(label => {
        label.style.color = '#d1d5db';
    });
}

// ============================================================
// FILTERS
// ============================================================

function initFilters() {
    const countryFilter = document.getElementById('countryFilter');
    const categoryFilter = document.getElementById('categoryFilter');
    const sortFilter = document.getElementById('sortFilter');

    [countryFilter, categoryFilter, sortFilter].forEach(filter => {
        if (filter) {
            filter.addEventListener('change', applyFilters);
        }
    });
}

function applyFilters() {
    const country = document.getElementById('countryFilter')?.value || '';
    const category = document.getElementById('categoryFilter')?.value || '';
    const sort = document.getElementById('sortFilter')?.value || 'rating';

    const params = new URLSearchParams();
    if (country) params.append('country', country);
    if (category) params.append('category', category);
    if (sort) params.append('sort', sort);

    window.location.href = '/places?' + params.toString();
}

// ============================================================
// UTILITY FUNCTIONS
// ============================================================

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `alert alert-${type}`;
    toast.textContent = message;
    toast.style.position = 'fixed';
    toast.style.top = '100px';
    toast.style.right = '20px';
    toast.style.zIndex = '9999';
    toast.style.minWidth = '250px';

    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(-10px)';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    });
});

// Auto-hide alerts after 5 seconds
document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
        alert.style.opacity = '0';
        alert.style.transform = 'translateY(-10px)';
        setTimeout(() => alert.remove(), 300);
    }, 5000);
});
