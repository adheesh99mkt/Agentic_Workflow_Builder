// Keycloak theme utility functions

function togglePasswordVisibility(id, btn) {
    const input = document.getElementById(id);
    const eye = btn.querySelector('.eye-icon');
    const eyeOff = btn.querySelector('.eye-off-icon');
    
    if (input.type === 'password') {
        input.type = 'text';
        eye.classList.add('hidden');
        eyeOff.classList.remove('hidden');
    } else {
        input.type = 'password';
        eye.classList.remove('hidden');
        eyeOff.classList.add('hidden');
    }
}

// Initialize password toggle buttons when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Add event listeners to all password toggle buttons
    const toggleButtons = document.querySelectorAll('.password-toggle');
    toggleButtons.forEach(button => {
        button.addEventListener('click', function() {
            const inputId = this.closest('.relative').querySelector('input[type="password"]').id;
            togglePasswordVisibility(inputId, this);
        });
    });
});