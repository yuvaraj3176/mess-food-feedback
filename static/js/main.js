/**
 * Mess Food Feedback System — Main JavaScript
 * Common utilities, form validation, and interactive widgets.
 */

document.addEventListener('DOMContentLoaded', function () {
    initStarRatings();
    initFlashDismiss();
    initSmoothScroll();
    initFormValidation();
    initAnimateOnScroll();
});

/* ========== Star Rating Widget ========== */
function initStarRatings() {
    const starContainers = document.querySelectorAll('.star-rating');
    starContainers.forEach(container => {
        const inputs = container.querySelectorAll('input[type="radio"]');
        const labels = container.querySelectorAll('label');

        labels.forEach(label => {
            label.addEventListener('mouseenter', function () {
                const value = this.getAttribute('for').split('-').pop();
                highlightStars(container, parseInt(value));
            });

            label.addEventListener('mouseleave', function () {
                const checked = container.querySelector('input:checked');
                if (checked) {
                    highlightStars(container, parseInt(checked.value));
                } else {
                    clearStars(container);
                }
            });
        });
    });
}

function highlightStars(container, rating) {
    const labels = container.querySelectorAll('label');
    labels.forEach(label => {
        const starValue = parseInt(label.getAttribute('for').split('-').pop());
        if (starValue <= rating) {
            label.style.color = '#F7C948';
            label.style.transform = 'scale(1.15)';
        } else {
            label.style.color = '#DEE2E6';
            label.style.transform = 'scale(1)';
        }
    });
}

function clearStars(container) {
    const labels = container.querySelectorAll('label');
    labels.forEach(label => {
        label.style.color = '#DEE2E6';
        label.style.transform = 'scale(1)';
    });
}

/* ========== Display Stars (read-only) ========== */
function renderStars(rating, maxStars = 5) {
    let html = '';
    for (let i = 1; i <= maxStars; i++) {
        if (i <= rating) {
            html += '<i class="bi bi-star-fill stars-display"></i>';
        } else {
            html += '<i class="bi bi-star stars-display star-empty"></i>';
        }
    }
    return html;
}

/* ========== Flash Message Auto-Dismiss ========== */
function initFlashDismiss() {
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(msg => {
        setTimeout(() => {
            msg.style.opacity = '0';
            msg.style.transform = 'translateY(-10px)';
            setTimeout(() => msg.remove(), 300);
        }, 5000);
    });
}

/* ========== Smooth Scroll ========== */
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

/* ========== Form Validation ========== */
function initFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(form => {
        form.addEventListener('submit', function (e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

/* ========== Animate on Scroll ========== */
function initAnimateOnScroll() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.animate-on-scroll').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
        el.style.transition = 'all 0.6s ease';
        observer.observe(el);
    });
}

/* ========== Toast Notification ========== */
function showToast(message, type = 'info', duration = 4000) {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }

    const icons = {
        success: 'bi-check-circle-fill',
        error: 'bi-x-circle-fill',
        warning: 'bi-exclamation-triangle-fill',
        info: 'bi-info-circle-fill'
    };

    const toast = document.createElement('div');
    toast.className = `custom-toast ${type}`;
    toast.innerHTML = `
        <i class="bi ${icons[type] || icons.info}" style="font-size: 1.3rem;"></i>
        <span>${message}</span>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

/* ========== Confirm Delete ========== */
function confirmDelete(event, itemName) {
    if (!confirm(`Are you sure you want to delete "${itemName}"? This action cannot be undone.`)) {
        event.preventDefault();
        return false;
    }
    return true;
}

/* ========== Format Date ========== */
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
    return new Date(dateString).toLocaleDateString('en-IN', options);
}
