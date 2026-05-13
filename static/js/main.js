/* ══════════════════════════════════════════════════════════════
   Campus Medical Report System - Frontend Logic
   ══════════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function() {
    initFacultyDepartmentCascade();
    initUsernamePreview();
    initPasswordStrength();
    initDateValidation();
    initFileUpload();
    initNotifications();
    initSidebar();
    initModals();
});

/* ── Faculty → Department Dropdown Cascade ───────────────────── */
function initFacultyDepartmentCascade() {
    const facultySelect = document.getElementById('faculty');
    const deptSelect = document.getElementById('department');
    if (!facultySelect || !deptSelect) return;

    const deptMap = {
        'FAS': [
            {name: 'Computer Science', code: 'COM'},
            {name: 'Physical Science', code: 'PS'}
        ],
        'FCBS': [
            {name: 'Languages and Communication Studies', code: 'LCS'},
            {name: 'Business and Management Studies', code: 'BMS'}
        ],
        'Siddha': [
            {name: 'Siddha Medicine', code: 'SM'}
        ]
    };

    facultySelect.addEventListener('change', function() {
        const faculty = this.value;
        deptSelect.innerHTML = '<option value="">Select Department</option>';
        if (deptMap[faculty]) {
            deptMap[faculty].forEach(function(dept) {
                const opt = document.createElement('option');
                opt.value = dept.name;
                opt.textContent = dept.name + ' (' + dept.code + ')';
                deptSelect.appendChild(opt);
            });
        }
    });
}

/* ── Auto Username Preview ───────────────────────────────────── */
function initUsernamePreview() {
    const regInput = document.getElementById('reg_number');
    const preview = document.getElementById('username-preview');
    if (!regInput || !preview) return;

    regInput.addEventListener('input', function() {
        const val = this.value.trim();
        const parts = val.split('/');
        if (parts.length >= 6) {
            const username = parts[3] + parts[4] + parts[5];
            preview.innerHTML = 'Your username will be: <strong>' + username + '</strong>';
            preview.style.display = 'block';
        } else {
            preview.style.display = 'none';
        }
    });
}

/* ── Password Strength Checker ───────────────────────────────── */
function initPasswordStrength() {
    const pwdInput = document.getElementById('password');
    const strengthFill = document.getElementById('strength-fill');
    const strengthText = document.getElementById('strength-text');
    if (!pwdInput || !strengthFill) return;

    pwdInput.addEventListener('input', function() {
        const pwd = this.value;
        let score = 0;
        let msgs = [];

        if (pwd.length >= 8) score++;
        else msgs.push('Min 8 characters');

        if (/[A-Z]/.test(pwd)) score++;
        else msgs.push('1 uppercase letter');

        if (/[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(pwd)) score++;
        else msgs.push('1 special symbol');

        strengthFill.className = 'strength-fill';
        if (score === 1) { strengthFill.classList.add('weak'); }
        else if (score === 2) { strengthFill.classList.add('medium'); }
        else if (score === 3) { strengthFill.classList.add('strong'); }

        if (strengthText) {
            if (score === 3) strengthText.textContent = '✓ Strong password';
            else strengthText.textContent = 'Required: ' + msgs.join(', ');
            strengthText.style.color = score === 3 ? '#10b981' : '#f59e0b';
        }
    });
}

/* ── Date Validation (14-day rule) ───────────────────────────── */
function initDateValidation() {
    const medDate = document.getElementById('medical_given_date');
    const fromDate = document.getElementById('leave_from');
    const toDate = document.getElementById('leave_to');
    const dateInfo = document.getElementById('date-info');
    if (!medDate || !fromDate || !toDate) return;

    function validate() {
        if (!medDate.value || !fromDate.value || !toDate.value) {
            if (dateInfo) dateInfo.style.display = 'none';
            return;
        }

        const today = new Date();
        today.setHours(0,0,0,0);
        const med = new Date(medDate.value);
        const from = new Date(fromDate.value);
        const to = new Date(toDate.value);

        let errors = [];
        let infos = [];

        // 14-day rule
        const daysSinceMedical = Math.floor((today - med) / (1000*60*60*24));
        if (daysSinceMedical > 14) {
            errors.push('Medical given date is more than 14 days ago (' + daysSinceMedical + ' days). Must be within 14 days.');
        } else {
            infos.push('Days since medical: ' + daysSinceMedical);
        }

        if (med > today) errors.push('Medical given date cannot be in the future.');
        if (to > today) errors.push('Leave end date cannot be after today.');
        if (from > to) errors.push('Leave start date must be before end date.');

        if (from.getTime() && to.getTime()) {
            const leaveDays = Math.floor((to - from) / (1000*60*60*24)) + 1;
            infos.push('Leave duration: ' + leaveDays + ' day(s)');
        }

        if (dateInfo) {
            dateInfo.style.display = 'block';
            if (errors.length > 0) {
                dateInfo.className = 'date-info error';
                dateInfo.innerHTML = '⚠ ' + errors.join('<br>⚠ ');
            } else {
                dateInfo.className = 'date-info';
                dateInfo.innerHTML = 'ℹ ' + infos.join(' | ');
            }
        }
    }

    medDate.addEventListener('change', validate);
    fromDate.addEventListener('change', validate);
    toDate.addEventListener('change', validate);
}

/* ── File Upload Preview ─────────────────────────────────────── */
function initFileUpload() {
    document.querySelectorAll('.file-upload-area').forEach(function(area) {
        const input = area.querySelector('input[type="file"]');
        const nameEl = area.querySelector('.file-name');
        if (!input) return;

        area.addEventListener('click', function() { input.click(); });
        area.addEventListener('dragover', function(e) { e.preventDefault(); area.style.borderColor = '#FFB56D'; });
        area.addEventListener('dragleave', function() { area.style.borderColor = ''; });
        area.addEventListener('drop', function(e) {
            e.preventDefault();
            area.style.borderColor = '';
            input.files = e.dataTransfer.files;
            updateFileName(input, nameEl);
        });
        input.addEventListener('change', function() { updateFileName(input, nameEl); });
    });

    function updateFileName(input, nameEl) {
        if (input.files.length > 0 && nameEl) {
            nameEl.textContent = '📎 ' + input.files[0].name;
        }
    }
}

/* ── Notification System ─────────────────────────────────────── */
function initNotifications() {
    const bell = document.getElementById('notification-bell');
    const dropdown = document.getElementById('notification-dropdown');
    if (!bell || !dropdown) return;

    bell.addEventListener('click', function(e) {
        e.stopPropagation();
        dropdown.classList.toggle('show');
        if (dropdown.classList.contains('show')) fetchNotifications();
    });

    document.addEventListener('click', function(e) {
        if (!dropdown.contains(e.target) && e.target !== bell) {
            dropdown.classList.remove('show');
        }
    });

    // Poll every 30 seconds
    setInterval(updateBadge, 30000);
    updateBadge();
}

function fetchNotifications() {
    fetch('/api/notifications/')
        .then(function(r) { return r.json(); })
        .then(function(data) {
            const list = document.getElementById('notification-list');
            const badge = document.getElementById('notification-count');
            if (!list) return;

            if (data.notifications.length === 0) {
                list.innerHTML = '<div class="notif-item" style="text-align:center;color:#94a3b8;">No new notifications</div>';
            } else {
                list.innerHTML = '';
                data.notifications.forEach(function(n) {
                    const div = document.createElement('div');
                    div.className = 'notif-item unread';
                    div.innerHTML = '<div>' + n.message + '</div><div class="notif-time">' + n.created_at + '</div>';
                    div.onclick = function() { markRead(n.id, div); };
                    list.appendChild(div);
                });
            }
            if (badge) {
                badge.textContent = data.count;
                badge.style.display = data.count > 0 ? 'flex' : 'none';
            }
        })
        .catch(function() {});
}

function updateBadge() {
    fetch('/api/notifications/')
        .then(function(r) { return r.json(); })
        .then(function(data) {
            const badge = document.getElementById('notification-count');
            if (badge) {
                badge.textContent = data.count;
                badge.style.display = data.count > 0 ? 'flex' : 'none';
            }
        })
        .catch(function() {});
}

function markRead(id, el) {
    fetch('/api/notifications/mark-read/' + id, { method: 'POST' })
        .then(function() {
            el.classList.remove('unread');
            updateBadge();
        });
}

function markAllRead() {
    fetch('/api/notifications/mark-all-read', { method: 'POST' })
        .then(function() { fetchNotifications(); });
}

/* ── Sidebar Toggle (Mobile) ────────────────────────────────── */
function initSidebar() {
    const toggle = document.getElementById('sidebar-toggle');
    const sidebar = document.getElementById('sidebar');
    if (!toggle || !sidebar) return;
    toggle.addEventListener('click', function() { sidebar.classList.toggle('open'); });
}

/* ── Reject Modal ────────────────────────────────────────────── */
function initModals() {
    document.querySelectorAll('[data-modal-close]').forEach(function(btn) {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.modal-overlay').forEach(function(m) { m.classList.remove('show'); });
        });
    });
}

function openRejectModal(reportId) {
    const modal = document.getElementById('reject-modal');
    const form = document.getElementById('reject-form');
    if (modal && form) {
        form.action = form.dataset.baseUrl.replace('REPORT_ID', reportId);
        modal.classList.add('show');
        modal.querySelector('textarea').value = '';
        modal.querySelector('textarea').focus();
    }
}

function closeModal() {
    document.querySelectorAll('.modal-overlay').forEach(function(m) { m.classList.remove('show'); });
}
