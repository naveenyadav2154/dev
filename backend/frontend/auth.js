// API Configuration
const isLocalFile = window.location.protocol === 'file:';
const API_BASE_URL = isLocalFile
    ? 'http://127.0.0.1:8000/api'
    : '/api';

// State
let isLoginMode = true;

// Check if already logged in on page load
document.addEventListener('DOMContentLoaded', () => {
    const token = getToken();
    if (token) {
        // Redirect to main app if already authenticated
        window.location.href = '/';
    }

    setupEventListeners();
});

// Setup event listeners
function setupEventListeners() {
    // Login form
    const loginForm = document.getElementById('loginForm');
    loginForm.addEventListener('submit', handleLogin);

    // Signup form
    const signupForm = document.getElementById('signupForm');
    signupForm.addEventListener('submit', handleSignup);

    // Enter key on inputs
    document.querySelectorAll('.auth-form input').forEach(input => {
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                const form = input.closest('form');
                if (form.id === 'loginForm' && isLoginMode) {
                    handleLogin(e);
                } else if (form.id === 'signupForm' && !isLoginMode) {
                    handleSignup(e);
                }
            }
        });
    });
}

// Toggle between login and signup
function toggleAuthMode() {
    isLoginMode = !isLoginMode;

    const loginForm = document.getElementById('loginForm');
    const signupForm = document.getElementById('signupForm');
    const switchText = document.getElementById('switchText');
    const switchBtn = document.getElementById('switchBtn');
    const authHeader = document.querySelector('.auth-header h1');
    const authSubheader = document.querySelector('.auth-header p');

    if (isLoginMode) {
        loginForm.classList.remove('hidden');
        signupForm.classList.add('hidden');
        switchText.textContent = "Don't have an account?";
        switchBtn.textContent = 'Sign Up';
        authHeader.textContent = 'Welcome Back';
        authSubheader.textContent = 'Sign in to manage your finances';
    } else {
        loginForm.classList.add('hidden');
        signupForm.classList.remove('hidden');
        switchText.textContent = 'Already have an account?';
        switchBtn.textContent = 'Sign In';
        authHeader.textContent = 'Create Account';
        authSubheader.textContent = 'Start your financial journey';
    }

    // Clear any messages
    showMessage('', '');
}

// Handle login
async function handleLogin(e) {
    e.preventDefault();

    const emailOrPhone = document.getElementById('loginEmailOrPhone').value.trim();
    const password = document.getElementById('loginPassword').value;
    const rememberMe = document.getElementById('rememberMe').checked;

    if (!emailOrPhone || !password) {
        showMessage('Please enter email/mobile and password', 'error');
        return;
    }

    // Determine if it's email or phone
    const isEmail = emailOrPhone.includes('@');

    const submitBtn = e.target.querySelector('button[type="submit"]');
    setLoading(submitBtn, true);

    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username: emailOrPhone,  // Backend uses username field for email/phone
                password: password
            })
        });

        const data = await response.json();

        if (response.ok) {
            // Store tokens
            storeTokens(data.tokens, rememberMe);
            storeUser(data.user);

            showMessage('Login successful! Redirecting...', 'success');

            // Redirect to main app
            setTimeout(() => {
                window.location.href = '/';
            }, 500);
        } else {
            showMessage(data.detail || 'Invalid username or password', 'error');
        }
    } catch (error) {
        console.error('Login error:', error);
        showMessage('Failed to connect to server. Please try again.', 'error');
    } finally {
        setLoading(submitBtn, false);
    }
}

// Handle signup
async function handleSignup(e) {
    e.preventDefault();

    const emailOrPhone = document.getElementById('signupEmailOrPhone').value.trim();
    const password = document.getElementById('signupPassword').value;
    const fullName = document.getElementById('signupFullName').value.trim();

    // Validation
    if (!emailOrPhone || !password) {
        showMessage('Please enter email/mobile and password', 'error');
        return;
    }

    if (password.length < 8) {
        showMessage('Password must be at least 8 characters', 'error');
        return;
    }

    // Determine if it's email or phone
    const isEmail = emailOrPhone.includes('@');
    const isPhone = /^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$/im.test(emailOrPhone);

    if (!isEmail && !isPhone) {
        showMessage('Please enter a valid email or mobile number', 'error');
        return;
    }

    const submitBtn = e.target.querySelector('button[type="submit"]');
    setLoading(submitBtn, true);

    // Build request body - use email/phone as username, default currency to INR
    const requestBody = {
        username: emailOrPhone,  // Use email/phone as username
        password: password,
        full_name: fullName || null,
        currency: 'INR',  // Default to INR
        timezone: 'Asia/Kolkata'
    };

    // Add email or phone to request
    if (isEmail) {
        requestBody.email = emailOrPhone;
    } else {
        requestBody.phone = emailOrPhone;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/auth/signup`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestBody)
        });

        const data = await response.json();

        if (response.ok) {
            // Store tokens
            storeTokens(data.tokens, true);
            storeUser(data.user);

            showMessage('Account created successfully! Redirecting...', 'success');

            // Redirect to main app
            setTimeout(() => {
                window.location.href = '/';
            }, 500);
        } else {
            showMessage(data.detail || 'Failed to create account', 'error');
        }
    } catch (error) {
        console.error('Signup error:', error);
        showMessage('Failed to connect to server. Please try again.', 'error');
    } finally {
        setLoading(submitBtn, false);
    }
}

// Toggle password visibility
function togglePassword(inputId) {
    const input = document.getElementById(inputId);
    const button = input.parentElement.querySelector('.toggle-password i');

    if (input.type === 'password') {
        input.type = 'text';
        button.classList.remove('fa-eye');
        button.classList.add('fa-eye-slash');
    } else {
        input.type = 'password';
        button.classList.remove('fa-eye-slash');
        button.classList.add('fa-eye');
    }
}

// Store tokens in localStorage or sessionStorage
function storeTokens(tokens, rememberMe) {
    const storage = rememberMe ? localStorage : sessionStorage;
    storage.setItem('access_token', tokens.access_token);
    storage.setItem('refresh_token', tokens.refresh_token);
    storage.setItem('token_expiry', Date.now() + (tokens.expires_in * 1000));
}

// Store user info
function storeUser(user) {
    const storage = localStorage.getItem('access_token') ? localStorage : sessionStorage;
    storage.setItem('user', JSON.stringify(user));
}

// Get token from storage
function getToken() {
    // Try localStorage first, then sessionStorage
    let token = localStorage.getItem('access_token');
    if (!token) {
        token = sessionStorage.getItem('access_token');
    }

    // Check if token is expired
    if (token) {
        const expiry = localStorage.getItem('token_expiry') || sessionStorage.getItem('token_expiry');
        if (expiry && Date.now() > parseInt(expiry)) {
            // Token expired, clear storage
            clearAuth();
            return null;
        }
    }

    return token;
}

// Get refresh token
function getRefreshToken() {
    let token = localStorage.getItem('refresh_token');
    if (!token) {
        token = sessionStorage.getItem('refresh_token');
    }
    return token;
}

// Get current user
function getCurrentUser() {
    const storage = localStorage.getItem('user') ? localStorage : sessionStorage;
    const user = storage.getItem('user');
    return user ? JSON.parse(user) : null;
}

// Clear authentication data
function clearAuth() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('token_expiry');
    localStorage.removeItem('user');
    sessionStorage.removeItem('access_token');
    sessionStorage.removeItem('refresh_token');
    sessionStorage.removeItem('token_expiry');
    sessionStorage.removeItem('user');
}

// Refresh access token
async function refreshAccessToken() {
    const refreshToken = getRefreshToken();
    if (!refreshToken) {
        return null;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/auth/refresh`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ refresh_token: refreshToken })
        });

        if (response.ok) {
            const data = await response.json();
            const rememberMe = localStorage.getItem('access_token') !== null;
            storeTokens(data, rememberMe);
            return data.access_token;
        } else {
            clearAuth();
            return null;
        }
    } catch (error) {
        console.error('Token refresh error:', error);
        clearAuth();
        return null;
    }
}

// Logout
async function logout() {
    clearAuth();
    window.location.href = '/static/auth.html';
}

// Show message
function showMessage(message, type) {
    const messageEl = document.getElementById('authMessage');
    messageEl.textContent = message;
    messageEl.className = 'auth-message';

    if (type) {
        messageEl.classList.add(type);
    }
}

// Set loading state
function setLoading(button, loading) {
    if (loading) {
        button.classList.add('btn-loading');
        button.disabled = true;
    } else {
        button.classList.remove('btn-loading');
        button.disabled = false;
    }
}

// Export functions for use in other scripts
window.auth = {
    getToken,
    getCurrentUser,
    clearAuth,
    logout,
    refreshAccessToken,
    API_BASE_URL
};

// Make functions available globally
window.toggleAuthMode = toggleAuthMode;
window.togglePassword = togglePassword;
