
document.addEventListener("DOMContentLoaded", function () {
    loadDashboardStats();
    loadRecentUsers();
});


// ======================================
// LOAD DASHBOARD STATISTICS
// ======================================

async function loadDashboardStats() {
    try {
        const response = await fetch("/admin/api/dashboard");

        if (response.status === 401) {
            window.location.href = "/login";
            return;
        }

        if (!response.ok) {
            throw new Error("Unable to load dashboard statistics");
        }

        const data = await response.json();

        document.getElementById("totalUsers").textContent =
            data.total_users ?? 0;

        document.getElementById("totalUrls").textContent =
            data.total_urls ?? 0;

        document.getElementById("safeUrls").textContent =
            data.safe_urls ?? 0;

        document.getElementById("suspiciousUrls").textContent =
            data.suspicious_urls ?? 0;

        document.getElementById("fakeUrls").textContent =
            data.fake_urls ?? 0;

    } catch (error) {
        console.error("Dashboard Error:", error);
    }
}


// ======================================
// LOAD RECENT REGISTERED USERS
// ======================================

async function loadRecentUsers() {
    const table = document.getElementById("usersTable");

    try {
        const response = await fetch("/admin/api/users");

        if (response.status === 401) {
            window.location.href = "/login";
            return;
        }

        if (!response.ok) {
            throw new Error("Unable to load registered users");
        }

        const users = await response.json();

        if (!users.length) {
            table.innerHTML = `
                <tr>
                    <td colspan="5">No registered users found.</td>
                </tr>
            `;
            return;
        }

        table.innerHTML = users.map(user => `
            <tr>
                <td>${escapeHTML(user.id)}</td>
                <td>${escapeHTML(user.username)}</td>
                <td>${escapeHTML(user.email)}</td>
                <td>${escapeHTML(user.mobile)}</td>
                <td>${escapeHTML(user.user_type)}</td>
            </tr>
        `).join("");

    } catch (error) {
        console.error("Users Error:", error);

        table.innerHTML = `
            <tr>
                <td colspan="5">Unable to load users.</td>
            </tr>
        `;
    }
}


// ======================================
// PREVENT HTML INJECTION
// ======================================

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, function (char) {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[char];
    });
}
