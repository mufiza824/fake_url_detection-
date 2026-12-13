
document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("searchHistory");
    const filterSelect = document.getElementById("filterHistory");
    const historyContainer = document.getElementById("allHistory");

    const pageInfo = document.getElementById("historyPageInfo");
    const prevButton = document.getElementById("prevHistory");
    const nextButton = document.getElementById("nextHistory");
    const currentPage = document.getElementById("currentHistoryPage");

    let allRecords = [];
    let currentPageNumber = 1;
    const recordsPerPage = 10;

    async function loadHistory() {
        try {
            const response = await fetch("/all-history-data");

            if (response.status === 401 || response.status === 403) {
                window.location.href = "/login";
                return;
            }

            if (!response.ok) {
                throw new Error("Unable to load history");
            }

            allRecords = await response.json();

            allRecords.sort((a, b) =>
                new Date(b.checked_at) - new Date(a.checked_at)
            );

            displayHistory();

        } catch (error) {
            console.error("History Error:", error);
            historyContainer.innerHTML =
                '<div class="empty-state"><h3>Unable to load history</h3><p>Please refresh the page.</p></div>';
        }
    }

    function displayHistory() {

        const searchText = searchInput.value.toLowerCase().trim();
        const selectedStatus = filterSelect.value.toLowerCase();

        const filteredRecords = allRecords.filter(record => {

            const url = (record.url || "").toLowerCase();
            const status = (record.status || "").toLowerCase();

            const matchesSearch = url.includes(searchText);

            const matchesStatus =
                selectedStatus === "all" || status === selectedStatus;

            return matchesSearch && matchesStatus;
        });

        const totalPages = Math.max(
            1,
            Math.ceil(filteredRecords.length / recordsPerPage)
        );

        if (currentPageNumber > totalPages) {
            currentPageNumber = totalPages;
        }

        const startIndex = (currentPageNumber - 1) * recordsPerPage;

        const pageRecords = filteredRecords.slice(
            startIndex,
            startIndex + recordsPerPage
        );

        historyContainer.innerHTML = "";

        if (pageRecords.length === 0) {

            historyContainer.innerHTML = `
                <div class="empty-state">
                    <div>🔍</div>
                    <h3>No URL History Found</h3>
                    <p>No records match your search or filter.</p>
                </div>
            `;

        } else {

            pageRecords.forEach(record => {

                const row = document.createElement("div");
                row.className = "history-row";

                const urlCell = document.createElement("span");
                urlCell.className = "history-url";
                urlCell.textContent = record.url || "-";

                const statusCell = document.createElement("span");
                const statusBadge = document.createElement("span");
                const status = (record.status || "Invalid").toLowerCase();

                statusBadge.className = "result-badge " + status;
                statusBadge.textContent = record.status || "Invalid";
                statusCell.appendChild(statusBadge);

                const scoreCell = document.createElement("span");
                   scoreCell.textContent =
                   (record.risk_score ?? 0) + "/100";

                const dateCell = document.createElement("span");
                dateCell.className = "history-date";

                if (record.checked_at) {
                    const date = new Date(record.checked_at);
                    dateCell.textContent = isNaN(date)
                    ? record.checked_at
                    : date.toLocaleString("en-IN", {
                    day: "2-digit",
                    month: "short",
                    year: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                    hour12: true
              });
                } else {
                    dateCell.textContent = "-";
                }

                row.appendChild(urlCell);
                row.appendChild(statusCell);
                row.appendChild(scoreCell);
                row.appendChild(dateCell);

                historyContainer.appendChild(row);
            });
        }

        pageInfo.textContent =
            `Showing ${filteredRecords.length === 0 ? 0 : startIndex + 1}-${Math.min(startIndex + recordsPerPage, filteredRecords.length)} of ${filteredRecords.length} records`;

        currentPage.textContent = currentPageNumber;

        prevButton.disabled = currentPageNumber === 1;
        nextButton.disabled = currentPageNumber === totalPages;
    }

    searchInput.addEventListener("input", function () {
        currentPageNumber = 1;
        displayHistory();
    });

    filterSelect.addEventListener("change", function () {
        currentPageNumber = 1;
        displayHistory();
    });

    prevButton.addEventListener("click", function () {
        if (currentPageNumber > 1) {
            currentPageNumber--;
            displayHistory();
        }
    });

    nextButton.addEventListener("click", function () {
        currentPageNumber++;
        displayHistory();
    });

    loadHistory();

});
