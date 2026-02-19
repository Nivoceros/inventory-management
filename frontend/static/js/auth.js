/**
 * Authentication JavaScript - Handles login, registration, and token management
 */

const API_BASE_URL = '/api';

/**
 * Display alert message to user
 */
function showAlert(message, type = 'info') {
    const alertDiv = document.getElementById('alert');
    if (!alertDiv) return;
    
    alertDiv.textContent = message;
    alertDiv.className = `alert ${type === 'error' ? 'alert-error' : 'alert-' + type} show`;
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        alertDiv.classList.remove('show');
    }, 5000);
}

/**
 * Store JWT token in localStorage
 */
function setToken(token) {
    localStorage.setItem('token', token);
}

/**
 * Get JWT token from localStorage
 */
function getToken() {
    return localStorage.getItem('token');
}

/**
 * Clear JWT token from localStorage
 */
function clearToken() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
}

/**
 * Store user info in localStorage
 */
function setUser(user) {
    localStorage.setItem('user', JSON.stringify(user));
}

/**
 * Get user info from localStorage
 */
function getUser() {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

/**
 * Check if user is authenticated
 */
function isAuthenticated() {
    return !!getToken();
}

/**
 * Get Authorization header for API requests
 */
function getAuthHeader() {
    const token = getToken();
    return {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
    };
}

/**
 * Register a new user
 */
async function handleRegister(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value.trim();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirm-password').value;
    
    // Client-side validation
    if (!username || !email || !password || !confirmPassword) {
        showAlert('All fields are required', 'error');
        return;
    }
    
    if (password !== confirmPassword) {
        showAlert('Passwords do not match', 'error');
        return;
    }
    
    if (password.length < 8) {
        showAlert('Password must be at least 8 characters', 'error');
        return;
    }
    
    if (!email.includes('@')) {
        showAlert('Invalid email address', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, password })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            showAlert(data.detail || 'Registration failed', 'error');
            return;
        }
        
        showAlert('Registration successful! Redirecting to login...', 'success');
        setTimeout(() => {
            window.location.href = '/login';
        }, 1500);
        
    } catch (error) {
        showAlert('Network error: ' + error.message, 'error');
    }
}

/**
 * Login user
 */
async function handleLogin(event) {
    event.preventDefault();
    
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    
    if (!username || !password) {
        showAlert('Username and password are required', 'error');
        return;
    }
    
    const submitBtn = event.target.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.disabled = true;
    submitBtn.textContent = 'Logging in...';
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            showAlert(data.detail || 'Login failed', 'error');
            submitBtn.disabled = false;
            submitBtn.textContent = originalText;
            return;
        }
        
        // Store token and user info
        setToken(data.access_token);
        setUser(data.user);
        
        showAlert('Login successful! Redirecting...', 'success');
        setTimeout(() => {
            window.location.href = '/dashboard';
        }, 1000);
        
    } catch (error) {
        showAlert('Network error: ' + error.message, 'error');
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
    }
}

/**
 * Logout user
 */
function handleLogout() {
    if (confirm('Are you sure you want to logout?')) {
        clearToken();
        window.location.href = '/login';
    }
}

/**
 * Check authentication and redirect if needed
 */
function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = '/login';
    }
}

/**
 * Redirect to dashboard if already authenticated
 */
function requireNoAuth() {
    if (isAuthenticated()) {
        window.location.href = '/dashboard';
    }
}

/**
 * Display current user info in navbar
 */
function displayUserInfo() {
    const user = getUser();
    if (user && document.getElementById('current-user')) {
        document.getElementById('current-user').textContent = user.username + ' (' + user.role + ')';
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    displayUserInfo();
});
