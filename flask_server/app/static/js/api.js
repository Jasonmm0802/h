const BASE_URL = '/api';

const api = {
    async request(endpoint, options = {}) {
        const token = localStorage.getItem('token');
        const headers = {
            'Content-Type': 'application/json',
            ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
            ...options.headers
        };

        const response = await fetch(`${BASE_URL}${endpoint}`, {
            ...options,
            headers
        });

        const text = await response.text();

        let data;
        try {
            data = text ? JSON.parse(text) : {};
        } catch (err) {
            console.error('後端回傳不是 JSON，實際內容：', text);
            throw new Error('後端回傳不是 JSON，請檢查 API 路徑或伺服器錯誤');
        }

        if (!response.ok) {
            throw new Error(data.message || '請求失敗');
        }
        return data;
    },

    get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    },

    post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
};

const auth = {
    getUser() {
        const userStr = localStorage.getItem('user');
        return userStr ? JSON.parse(userStr) : null;
    },
    logout() {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        window.location.href = 'index.html';
    },
    isLoggedIn() {
        return !!localStorage.getItem('token');
    }
};

// UI Helpers
function updateNavbar() {
    const navLinks = document.getElementById('nav-links');
    if (!navLinks) return;

    const user = auth.getUser();
    if (user) {
        let html = `
            <a href="dashboard.html">控制面板</a>
        `;
        if (user.role === 'USER') {
            html += `
                <a href="map.html">任務地圖</a>
                <a href="rewards.html">積分兌換</a>
            `;
        }
        html += `
            <span class="badge badge-${user.role.toLowerCase()}">${user.name} (${user.role})</span>
            <button onclick="auth.logout()" class="btn btn-secondary">登出</button>
        `;
        navLinks.innerHTML = html;
    } else {
        navLinks.innerHTML = `
            <a href="login.html" class="btn btn-secondary">登入</a>
            <a href="register.html" class="btn btn-primary">註冊</a>
        `;
    }
}
