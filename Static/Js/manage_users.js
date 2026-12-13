
document.addEventListener("DOMContentLoaded", function () {

    const usersTable = document.getElementById("usersTable");
    const totalUsers = document.getElementById("totalUsers");
    const searchInput = document.getElementById("searchInput");
    const searchButton = document.getElementById("searchButton");
    const tableInfo = document.getElementById("tableInfo");

    let searchTimeout;


    // =====================================================
    // ESCAPE HTML - SECURITY
    // =====================================================

    function escapeHTML(value) {

        return String(value ?? "").replace(/[&<>"']/g, function (char) {

            const entities = {
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#039;"
            };

            return entities[char];

        });

    }


    // =====================================================
    // LOAD USERS FROM DATABASE
    // =====================================================

    async function loadUsers(search = "") {

        usersTable.innerHTML = `
            <tr>
                <td colspan="5" class="loading-message">
                    Loading users...
                </td>
            </tr>
        `;

        try {

            const response = await fetch(
                `/admin/api/manage-users?search=${encodeURIComponent(search)}`,
                {
                    method: "GET",
                    credentials: "same-origin"
                }
            );


            // ADMIN SESSION CHECK

            if (response.status === 401 || response.redirected) {

                window.location.href = "/login";
                return;

            }


            if (!response.ok) {

                throw new Error("Unable to load users.");

            }


            const data = await response.json();


            if (!data.success) {

                throw new Error("User data could not be loaded.");

            }


            // UPDATE TOTAL USERS

            totalUsers.textContent = data.total;


            // DISPLAY USERS

            displayUsers(data.users);

        }

        catch (error) {

            console.error("MANAGE USERS ERROR:", error);

            usersTable.innerHTML = `
                <tr>
                    <td colspan="5" class="error-message">
                        Unable to load users. Please try again.
                    </td>
                </tr>
            `;

            totalUsers.textContent = "0";
            tableInfo.textContent = "Unable to load user records.";

        }

    }


    // =====================================================
    // DISPLAY USERS IN TABLE
    // =====================================================

    function displayUsers(users) {

        if (!users || users.length === 0) {

            usersTable.innerHTML = `
                <tr>
                    <td colspan="5" class="empty-message">
                        No registered users found.
                    </td>
                </tr>
            `;

            tableInfo.textContent = "No user records found.";

            return;

        }


        let rows = "";


        users.forEach(function (user) {

            rows += `
                <tr>

                    <td>#${escapeHTML(user.id)}</td>

                    <td>
                        <strong>${escapeHTML(user.username)}</strong>
                    </td>

                    <td>${escapeHTML(user.email)}</td>

                    <td>${escapeHTML(user.mobile)}</td>

                    <td>
                        <span class="user-badge">
                            ${escapeHTML(user.user_type)}
                        </span>
                    </td>

                </tr>
            `;

        });


        usersTable.innerHTML = rows;

        tableInfo.textContent =
            `Showing ${users.length} registered user(s).`;

    }


    // =====================================================
    // SEARCH BUTTON
    // =====================================================

    searchButton.addEventListener("click", function () {

        loadUsers(searchInput.value);

    });


    // =====================================================
    // SEARCH ON ENTER KEY
    // =====================================================

    searchInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {

            event.preventDefault();

            loadUsers(searchInput.value);

        }

    });


    // =====================================================
    // AUTOMATIC SEARCH WHILE TYPING
    // =====================================================

    searchInput.addEventListener("input", function () {

        clearTimeout(searchTimeout);

        searchTimeout = setTimeout(function () {

            loadUsers(searchInput.value);

        }, 400);

    });


    // =====================================================
    // INITIAL LOAD
    // =====================================================

    loadUsers();

});
