
document.addEventListener("DOMContentLoaded", function () {

    const historyTable = document.getElementById("historyTable");
    const totalRecords = document.getElementById("totalRecords");
    const searchInput = document.getElementById("searchInput");
    const searchButton = document.getElementById("searchButton");
    const tableInfo = document.getElementById("tableInfo");

    let historyData = [];

    // ======================================
    // SAFE HTML
    // ======================================

    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, function (char) {
            return {
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#039;"
            }[char];
        });
    }

    // ======================================
    // FORMAT DATE AND TIME
    // ======================================

    function formatDate(dateValue) {

        if (!dateValue) {
            return "N/A";
        }

        const date = new Date(dateValue);

        if (isNaN(date.getTime())) {
            return escapeHTML(dateValue);
        }

        return date.toLocaleString("en-IN", {
            day: "2-digit",
            month: "short",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
            hour12: true
        });
    }

    // ======================================
    // DISPLAY HISTORY
    // ======================================

    function displayHistory(records) {

        totalRecords.textContent = historyData.length;

        if (records.length === 0) {

            historyTable.innerHTML = `
                <tr>
                    <td colspan="4" class="loading-message">
                        No password history records found.
                    </td>
                </tr>
            `;

            tableInfo.textContent = "Showing 0 records";
            return;
        }

        historyTable.innerHTML = records.map((record, index) => {

            return `
                <tr>
                    <td>${index + 1}</td>
                    <td>${escapeHTML(record.username)}</td>
                    <td>${escapeHTML(record.change_type)}</td>
                    <td>${formatDate(record.changed_at)}</td>
                </tr>
            `;

        }).join("");

        tableInfo.textContent =
            `Showing ${records.length} of ${historyData.length} records`;
    }

    // ======================================
    // LOAD PASSWORD HISTORY
    // ======================================

    async function loadPasswordHistory() {

        historyTable.innerHTML = `
            <tr>
                <td colspan="4" class="loading-message">
                    Loading password history...
                </td>
            </tr>
        `;

        try {

            const response = await fetch("/admin/api/password-history");

            if (response.status === 401) {
                window.location.href = "/login";
                return;
            }

            if (!response.ok) {
                throw new Error("Unable to load password history.");
            }

            historyData = await response.json();

            displayHistory(historyData);

        } catch (error) {

            console.error("Password History Error:", error);

            historyTable.innerHTML = `
                <tr>
                    <td colspan="4" class="loading-message">
                        Unable to load password history.
                    </td>
                </tr>
            `;

            totalRecords.textContent = "0";
            tableInfo.textContent = "Failed to load records.";
        }
    }

    // ======================================
    // SEARCH HISTORY
    // ======================================

    function searchHistory() {

        const searchValue = searchInput.value.trim().toLowerCase();

        const filteredRecords = historyData.filter(record => {

            return (
                String(record.username || "").toLowerCase().includes(searchValue) ||
                String(record.change_type || "").toLowerCase().includes(searchValue)
            );

        });

        displayHistory(filteredRecords);
    }

    searchButton.addEventListener("click", searchHistory);

    searchInput.addEventListener("input", searchHistory);

    // ======================================
    // INITIAL LOAD
    // ======================================

    loadPasswordHistory();

});
