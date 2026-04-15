/**
 * Shared auth helpers — included in every protected page.
 * Redirects to /login.html if no valid token is stored.
 */

const API_BASE = "/api/v1";

function getToken() {
    return localStorage.getItem("auth_token");
}

function getUsername() {
    return localStorage.getItem("auth_username") || "User";
}

function logout() {
    localStorage.removeItem("auth_token");
    localStorage.removeItem("auth_username");
    window.location.href = "/login.html";
}

/** Fetch wrapper that automatically adds Authorization header. */
async function apiFetch(url, options = {}) {
    const token = getToken();
    const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
    if (token) headers["Authorization"] = `Bearer ${token}`;

    const res = await fetch(url, { ...options, headers });

    if (res.status === 401) {
        logout();
        throw new Error("Session expired. Please log in again.");
    }
    return res;
}

/** Guard: redirect to login if not authenticated. */
async function requireAuth() {
    const token = getToken();
    if (!token) {
        window.location.href = `/login.html?next=${encodeURIComponent(window.location.pathname)}`;
        return false;
    }
    try {
        const res = await fetch(`${API_BASE}/auth/me`, {
            headers: { Authorization: `Bearer ${token}` },
        });
        if (!res.ok) throw new Error("invalid");
        return true;
    } catch {
        logout();
        return false;
    }
}

/** Inject username + logout button into .nav element. */
function injectUserMenu() {
    const nav = document.querySelector(".nav");
    if (!nav) return;
    const userEl = document.createElement("span");
    userEl.className = "nav-user";
    userEl.innerHTML = `
        <span class="nav-username">${getUsername()}</span>
        <button class="btn-logout" onclick="logout()">Sign out</button>
    `;
    nav.appendChild(userEl);
}

// Auto-run on every protected page
(async () => {
    const ok = await requireAuth();
    if (ok) injectUserMenu();
})();
