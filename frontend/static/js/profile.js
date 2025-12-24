// profile.js: Handles My Profile modal open/close, form submission, and toast


document.addEventListener('DOMContentLoaded', function() {
    // Modal elements
    const modal = document.getElementById('profileModal');
    const openBtn = document.getElementById('openProfileModalBtn');
    const closeBtn = document.getElementById('closeProfileModalBtn');
    const overlay = document.getElementById('profileModalOverlay');
    const form = document.getElementById('profileForm');
    const saveBtn = document.getElementById('saveProfileBtn');
    const toast = document.getElementById('profileToast');
    const loading = document.getElementById('profileModalLoading');
    let editBtn = document.getElementById('editProfileBtn');

    // Helper: fill modal fields from user data
    function fillProfileFields(user, editable=false) {
        if (!user) return;
        form.name.value = user.username || '';
        form.email.value = user.email || '';
        form.phone.value = user.phone || '';
        form.age.value = user.age || '';
        if (user.gender) {
            let g = user.gender.toLowerCase();
            form.gender.forEach(r => r.checked = (r.value === g));
        } else {
            form.gender.forEach(r => r.checked = false);
        }
        form.state.value = user.state || '';
        form.profession.value = user.profession || '';
        form.category.value = user.category || '';
        // Disable/enable fields
        Array.from(form.elements).forEach(el => {
            if (el.name === 'email') el.readOnly = true;
            else if (el.type === 'radio') el.disabled = !editable;
            else el.readOnly = !editable;
        });
        if (saveBtn) saveBtn.style.display = editable ? '' : 'none';
        if (editBtn) editBtn.style.display = editable ? 'none' : '';
    }

    // Open modal and fetch user details
    async function openModal() {
        if (modal) {
            modal.classList.remove('hidden');
            modal.classList.add('flex');
            setTimeout(() => modal.classList.add('modal-in'), 10);
        }
        if (overlay) overlay.classList.remove('hidden');
        // Fetch user details
        try {
            const res = await fetch('/profile', { method: 'GET' });
            const data = await res.json();
            if (data.success && data.user) {
                fillProfileFields(data.user, false);
            }
        } catch {}
    }
    function closeModal() {
        if (modal) {
            modal.classList.remove('modal-in');
            setTimeout(() => modal.classList.add('hidden'), 200);
            modal.classList.remove('flex');
        }
        if (overlay) overlay.classList.add('hidden');
    }
    if (openBtn) openBtn.addEventListener('click', openModal);
    if (closeBtn) closeBtn.addEventListener('click', closeModal);
    if (overlay) overlay.addEventListener('click', closeModal);

    // Edit button logic
    if (!editBtn) {
        editBtn = document.createElement('button');
        editBtn.id = 'editProfileBtn';
        editBtn.type = 'button';
        editBtn.className = 'btn-save w-full mb-2';
        editBtn.textContent = 'Edit';
        saveBtn.parentNode.insertBefore(editBtn, saveBtn);
    }
    editBtn.addEventListener('click', async function() {
        // Enable editing
        try {
            const res = await fetch('/profile', { method: 'GET' });
            const data = await res.json();
            if (data.success && data.user) {
                fillProfileFields(data.user, true);
            }
        } catch {}
    });

    // Form submit
    if (form) {
        form.addEventListener('submit', async function(e) {
            e.preventDefault();
            if (saveBtn) saveBtn.disabled = true;
            if (loading) loading.classList.remove('hidden');
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());
            try {
                const res = await fetch('/profile', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
                if (res.ok) {
                    showToast('Profile updated successfully!', true);
                    setTimeout(() => {
                        closeModal();
                        window.location.reload();
                    }, 1200);
                } else {
                    showToast('Failed to update profile.', false);
                }
            } catch {
                showToast('Network error.', false);
            } finally {
                if (saveBtn) saveBtn.disabled = false;
                if (loading) loading.classList.add('hidden');
            }
        });
    }
    function showToast(msg, success) {
        if (!toast) return;
        toast.textContent = msg;
        toast.className = success ? 'toast toast-success' : 'toast toast-error';
        toast.classList.remove('hidden');
        setTimeout(() => toast.classList.add('hidden'), 1800);
    }
});
