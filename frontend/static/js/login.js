/**
 * Login Page JavaScript Functionality
 * Handles password visibility toggle and form interactions
 */

// Toggle password visibility
function togglePassword(inputId) {
    const passwordInput = document.getElementById(inputId);
    // Handle both underscore and dash patterns for icon IDs
    let iconId = inputId + '-icon';
    let passwordIcon = document.getElementById(iconId);
    
    // Fallback for different naming conventions
    if (!passwordIcon) {
        iconId = inputId.replace('_', '-') + '-icon';
        passwordIcon = document.getElementById(iconId);
    }
    
    if (passwordInput && passwordIcon) {
        if (passwordInput.type === 'password') {
            passwordInput.type = 'text';
            passwordIcon.classList.remove('fa-eye');
            passwordIcon.classList.add('fa-eye-slash');
        } else {
            passwordInput.type = 'password';
            passwordIcon.classList.remove('fa-eye-slash');
            passwordIcon.classList.add('fa-eye');
        }
    }
}

// Initialize page functionality when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Form validation and enhancement
    const loginForm = document.getElementById('loginForm');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    
    // Add form submission handling
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            // Basic client-side validation
            if (!emailInput.value.trim() || !passwordInput.value.trim()) {
                e.preventDefault();
                showAlert('Please fill in all fields', 'error');
                return;
            }
            
            // Email format validation
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(emailInput.value.trim())) {
                e.preventDefault();
                showAlert('Please enter a valid email address', 'error');
                return;
            }
        });
    }
    
    // Add enter key support for password toggle
    const passwordToggle = document.querySelector('button[onclick*="togglePassword"]');
    if (passwordToggle) {
        passwordToggle.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                togglePassword('password');
            }
        });
    }
    
    // Auto-focus first empty field
    if (emailInput && !emailInput.value.trim()) {
        emailInput.focus();
    } else if (passwordInput && !passwordInput.value.trim()) {
        passwordInput.focus();
    }
});

// Show alert messages
function showAlert(message, type = 'info') {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} mb-4 p-3 rounded-lg`;
    
    if (type === 'error') {
        alertDiv.className += ' bg-red-100 border border-red-400 text-red-700';
    } else if (type === 'success') {
        alertDiv.className += ' bg-green-100 border border-green-400 text-green-700';
    } else {
        alertDiv.className += ' bg-blue-100 border border-blue-400 text-blue-700';
    }
    
    alertDiv.textContent = message;
    
    // Insert at top of form
    const form = document.getElementById('loginForm');
    if (form) {
        form.insertBefore(alertDiv, form.firstChild);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.parentNode.removeChild(alertDiv);
            }
        }, 5000);
    }
}

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + Enter to submit form
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        const submitButton = document.querySelector('button[type="submit"]');
        if (submitButton) {
            submitButton.click();
        }
    }
});

console.log('Login.js loaded successfully - Password toggle functionality enabled');
