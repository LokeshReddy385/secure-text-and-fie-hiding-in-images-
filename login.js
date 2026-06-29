document.getElementById('login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    const errorDiv = document.getElementById('error-message');
    
    // Input validation
    if (!username || !password) {
        errorDiv.textContent = 'Username and password are required';
        errorDiv.classList.remove('hidden');
        return;
    }
    
    if (username.length > 50 || password.length > 100) {
        errorDiv.textContent = 'Invalid credentials';
        errorDiv.classList.remove('hidden');
        return;
    }
    
    try {
        // Simple validation
        if (username === 'admin' && password === 'admin') {
            // Store session
            sessionStorage.setItem('authenticated', 'true');
            sessionStorage.setItem('username', username);
            
            // Redirect to project
            window.location.href = '/project';
        } else {
            errorDiv.textContent = 'Invalid username or password';
            errorDiv.classList.remove('hidden');
            
            // Hide error after 3 seconds
            setTimeout(() => {
                errorDiv.classList.add('hidden');
            }, 3000);
        }
    } catch (error) {
        console.error('Login error:', error);
        errorDiv.textContent = 'Login failed. Please try again.';
        errorDiv.classList.remove('hidden');
    }
});