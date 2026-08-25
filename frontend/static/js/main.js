/**
 * Main Client-Side UX Helpers
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Initialize Bootstrap Tooltips & Popovers
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));

    // 2. Auto dismiss flash alerts after 6 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 6000);
    });

    // 3. Mobile Sidebar Toggle
    const sidebarToggleBtn = document.getElementById('sidebarToggleBtn');
    const sidebar = document.querySelector('.sidebar');
    if (sidebarToggleBtn && sidebar) {
        sidebarToggleBtn.addEventListener('click', () => {
            sidebar.classList.toggle('show');
        });
    }

    // 4. Notification Mark-as-read
    document.querySelectorAll('.btn-mark-read').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.preventDefault();
            const notifId = btn.getAttribute('data-notif-id');
            const notifItem = document.getElementById(`notif-item-${notifId}`);
            
            try {
                const res = await fetch(`/student/notifications/${notifId}/mark-read`, {
                    method: 'POST',
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest',
                        'Content-Type': 'application/json'
                    }
                });
                if (res.ok) {
                    if (notifItem) notifItem.remove();
                    // Update badge count
                    const badge = document.getElementById('notifBadge');
                    if (badge) {
                        let count = parseInt(badge.innerText, 10) - 1;
                        if (count <= 0) badge.style.display = 'none';
                        else badge.innerText = count;
                    }
                }
            } catch (err) {
                console.error('Error marking notification read:', err);
            }
        });
    });

    // 5. Prediction Execution Loading State
    const predictForm = document.getElementById('predictForm');
    const predictBtn = document.getElementById('runPredictionBtn');
    if (predictForm && predictBtn) {
        predictForm.addEventListener('submit', () => {
            predictBtn.disabled = true;
            predictBtn.innerHTML = `
                <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                Evaluating Profile with ML Pipeline...
            `;
        });
    }
});
