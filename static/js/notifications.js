/**
 * Browser Notification API Handler
 * Handles push notifications for low-rating alerts.
 * Developed by: Member 4
 */

/* ========== Request Notification Permission ========== */
function requestNotificationPermission() {
    if (!('Notification' in window)) {
        console.log('Browser does not support notifications');
        return;
    }

    if (Notification.permission === 'default') {
        Notification.requestPermission().then(permission => {
            if (permission === 'granted') {
                console.log('🔔 Notification permission granted');
            }
        });
    }
}

/* ========== Send Browser Notification ========== */
function sendBrowserNotification(title, body, icon = '🍽️') {
    if (!('Notification' in window)) return;

    if (Notification.permission === 'granted') {
        const notification = new Notification(title, {
            body: body,
            icon: '/static/images/hero_bg.png',
            badge: '/static/images/hero_bg.png',
            tag: 'mess-feedback-alert',
            requireInteraction: false,
            silent: false
        });

        // Auto-close after 6 seconds
        setTimeout(() => notification.close(), 6000);

        // Focus window on click
        notification.onclick = function () {
            window.focus();
            notification.close();
        };
    } else if (Notification.permission === 'default') {
        requestNotificationPermission();
    }
}

/* ========== In-App Notification Bell ========== */
let notificationQueue = [];

function addNotification(message, type = 'info') {
    notificationQueue.push({
        message: message,
        type: type,
        timestamp: new Date().toLocaleTimeString('en-IN'),
        read: false
    });

    // Keep only last 20 notifications
    if (notificationQueue.length > 20) {
        notificationQueue.shift();
    }

    // Update badge
    updateNotificationBadge();
}

function updateNotificationBadge() {
    const unread = notificationQueue.filter(n => !n.read).length;
    const badge = document.getElementById('notification-badge');
    if (badge) {
        badge.textContent = unread;
        badge.style.display = unread > 0 ? 'inline-block' : 'none';
    }
}

/* ========== Request Permission on Page Load ========== */
document.addEventListener('DOMContentLoaded', function () {
    // Request notifications after a small delay
    setTimeout(requestNotificationPermission, 2000);
});
