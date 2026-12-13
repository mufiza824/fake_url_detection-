
document.addEventListener("DOMContentLoaded", function () {

    const feedbackTable = document.getElementById("feedbackTable");
    const totalFeedback = document.getElementById("totalFeedback");
    const searchInput = document.getElementById("searchInput");
    const searchButton = document.getElementById("searchButton");
    const tableInfo = document.getElementById("tableInfo");
    
    async function loadFeedback(search = "") {

        try {
            const response = await fetch(
                `/admin/api/manage-feedback?search=${encodeURIComponent(search)}`
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Unable to load feedback.");
            }

            feedbackTable.innerHTML = "";
            totalFeedback.textContent = data.total;

            if (data.feedbacks.length === 0) {
                const row = document.createElement("tr");
                const cell = document.createElement("td");

                cell.colSpan = 5;
                cell.textContent = "No feedback found.";
                cell.style.textAlign = "center";

                row.appendChild(cell);
                feedbackTable.appendChild(row);

                tableInfo.textContent = "No feedback records found.";
                return;
            }

            data.feedbacks.forEach(function (item) {

                const row = document.createElement("tr");

                const idCell = document.createElement("td");
                idCell.textContent = item.id ?? "-";

                const usernameCell = document.createElement("td");
                usernameCell.textContent = item.username || "Unknown";

                const ratingCell = document.createElement("td");
                const rating = Math.min(5, Math.max(0, Number(item.rating) || 0));
                ratingCell.textContent =
                    "★".repeat(rating) + "☆".repeat(5 - rating);

                const messageCell = document.createElement("td");
                messageCell.textContent = item.message || "-";

                const dateCell = document.createElement("td");
                dateCell.textContent = item.created_at
                    ? String(item.created_at).replace("T", " ")
                    : "-";

                row.append(
                    idCell,
                    usernameCell,
                    ratingCell,
                    messageCell,
                    dateCell
                );

                feedbackTable.appendChild(row);
            });

            tableInfo.textContent =
                `Showing ${data.feedbacks.length} feedback record(s).`;

        } catch (error) {
            console.error("Feedback Error:", error);
            feedbackTable.innerHTML = "";

            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 5;
            cell.textContent = error.message;
            cell.style.textAlign = "center";

            row.appendChild(cell);
            feedbackTable.appendChild(row);
        }
    }

    if (searchButton) {
        searchButton.addEventListener("click", function () {
            loadFeedback(searchInput.value);
        });
    }

    if (searchInput) {
        searchInput.addEventListener("keydown", function (event) {
            if (event.key === "Enter") {
                loadFeedback(searchInput.value);
            }
        });
    }

    loadFeedback();

});
