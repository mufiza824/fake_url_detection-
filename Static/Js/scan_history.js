
document.addEventListener("DOMContentLoaded", function () {

    // =====================================
    // GET HTML ELEMENTS
    // =====================================

    const scansTable = document.getElementById("scansTable");
    const totalScans = document.getElementById("totalScans");
    const searchInput = document.getElementById("searchInput");
    const searchButton = document.getElementById("searchButton");
    const tableInfo = document.getElementById("tableInfo");


    // =====================================
    // ESCAPE HTML FOR SECURITY
    // =====================================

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


    // =====================================
    // FORMAT DATE AND TIME
    // =====================================

    function formatDateTime(value) {

        if (!value) {
            return "Not available";
        }

        const date = new Date(value);

        if (isNaN(date.getTime())) {
            return escapeHTML(value);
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


    // =====================================
    // STATUS BADGE
    // =====================================

    function getStatusBadge(status) {

        const value = String(status ?? "").trim().toLowerCase();

        let statusClass = "status-invalid";

        if (value === "safe") {
            statusClass = "status-safe";
        }
        else if (value === "suspicious") {
            statusClass = "status-suspicious";
        }
        else if (value === "fake") {
            statusClass = "status-fake";
        }
        else if (value === "invalid" || value === "invalid url") {
            statusClass = "status-invalid";
        }

        return `
            <span class="status-badge ${statusClass}">
                ${escapeHTML(status || "Unknown")}
            </span>
        `;

    }


    // =====================================
    // DISPLAY SCAN RECORDS
    // =====================================

    function displayScans(scans) {

        if (!scans || scans.length === 0) {

            scansTable.innerHTML = `
                <tr>
                    <td colspan="8" class="empty-message">
                        No scan records found.
                    </td>
                </tr>
            `;

            tableInfo.textContent = "No records found.";

            return;

        }


        let rows = "";

        scans.forEach(function (scan) {

            rows += `
                <tr>

                    <td>${escapeHTML(scan.scan_id)}</td>

                    <td>${escapeHTML(scan.user_id)}</td>

                    <td class="url-cell">
                        ${escapeHTML(scan.url)}
                    </td>

                    <td class="domain-cell">
                        ${escapeHTML(scan.domain)}
                    </td>

                    <td>
                        ${getStatusBadge(scan.status)}
                    </td>

                    <td>
                        ${escapeHTML(scan.risk_score ?? "N/A")}
                    </td>

                    <td class="reason-cell">
                        ${escapeHTML(scan.reason || "Not available")}
                    </td>

                    <td class="date-cell">
                        ${formatDateTime(scan.checked_at)}
                    </td>

                </tr>
            `;

        });


        scansTable.innerHTML = rows;

        tableInfo.textContent =
            `Showing ${scans.length} scan record(s).`;

    }


    // =====================================
    // LOAD SCAN HISTORY FROM API
    // =====================================

    async function loadScanHistory(search = "") {

        scansTable.innerHTML = `
            <tr>
                <td colspan="8" class="loading-message">
                    Loading scan history...
                </td>
            </tr>
        `;

        tableInfo.textContent = "Loading records...";


        try {

            const response = await fetch(
                `/admin/api/scan-history?search=${encodeURIComponent(search)}`,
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
                throw new Error("Unable to fetch scan history.");
            }


            const data = await response.json();


            if (!data.success) {
                throw new Error("Scan history loading failed.");
            }


            // UPDATE TOTAL COUNT

            totalScans.textContent = data.total ?? 0;


            // DISPLAY TABLE

            displayScans(data.scans || []);


        }

        catch (error) {

            console.error("SCAN HISTORY ERROR:", error);

            scansTable.innerHTML = `
                <tr>
                    <td colspan="8" class="empty-message">
                        Unable to load scan history. Please try again.
                    </td>
                </tr>
            `;

            tableInfo.textContent = "Error loading records.";

        }

    }


    // =====================================
    // SEARCH BUTTON
    // =====================================

    searchButton.addEventListener("click", function () {

        loadScanHistory(searchInput.value);

    });


    // =====================================
    // SEARCH ON ENTER KEY
    // =====================================

    searchInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {

            loadScanHistory(searchInput.value);

        }

    });


    // =====================================
    // AUTOMATIC SEARCH
    // =====================================

    let searchTimer;

    searchInput.addEventListener("input", function () {

        clearTimeout(searchTimer);

        searchTimer = setTimeout(function () {

            loadScanHistory(searchInput.value);

        }, 400);

    });


    // =====================================
    // INITIAL LOAD
    // =====================================

    loadScanHistory();


});
