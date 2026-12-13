document.addEventListener("DOMContentLoaded", function () {
    loadStats();
    loadHistory();

    // ==================================================
    // PRESS ENTER TO CHECK URL
    // ==================================================

    const urlInput = document.getElementById("urlInput");

    if (urlInput) {
        urlInput.addEventListener("keypress", function (event) {
            if (event.key === "Enter") {
                checkURL();
            }
        });
    }
    
    
});
// ==================================================
// CHECK URL
// ==================================================

async function checkURL() {

    const input = document.getElementById("urlInput");
    const button = document.getElementById("checkUrlBtn");
    const result = document.getElementById("result");

    const url = input.value.trim();

    if (url === "") {
    Swal.fire({
    icon: "warning",
    title: "URL Required",
    text: "Please enter a URL.",
    confirmButtonText: "OK"
});        input.focus();
        return;
    }

    button.disabled = true;
    button.textContent = "Checking...";

    result.style.display = "block";
    result.textContent = "Please wait, checking URL...";

    try {

        const response = await fetch("/check-url", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                url: url
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to check URL");
        }

        showResult(data);

        await loadStats();
        await loadHistory();

    }

    catch (error) {

        console.error("URL Check Error:", error);

        result.textContent = error.message;

    }

    finally {

        button.disabled = false;
        button.textContent = "Check URL →";

    }

}


// ==================================================
// SHOW URL CHECK RESULT
// ==================================================

function showResult(data) {

    const result = document.getElementById("result");

    const status = String(data.status || "Unknown");
    const className = status.toLowerCase();

    const title = document.createElement("h3");
    title.textContent = status + " URL";
    title.className = "result-title " + className;

    const score = document.createElement("p");
    score.className = "result-score";
    score.textContent =
        "Risk Score: " + (data.score ?? 0) + "/100";

    result.innerHTML = "";

    result.appendChild(title);
    result.appendChild(score);

    if (Array.isArray(data.reasons) && data.reasons.length > 0) {

        const heading = document.createElement("h4");
        heading.textContent = "Reasons:";

        const list = document.createElement("ul");

        data.reasons.forEach(function (reason) {

            const item = document.createElement("li");
            item.textContent = reason;

            list.appendChild(item);

        });

        result.appendChild(heading);
        result.appendChild(list);

    }

    result.style.display = "block";

    // Scroll only if needed; this is outside the profile popup.
    result.scrollIntoView({
        behavior: "smooth",
        block: "nearest"
    });

}


// ==================================================
// LOAD STATISTICS
// ==================================================

async function loadStats() {

    try {

        const response = await fetch("/stats");

        if (!response.ok) {
            throw new Error("Unable to load statistics");
        }

        const data = await response.json();

        document.getElementById("totalScans").textContent =
            data.total ?? 0;

        document.getElementById("safeScans").textContent =
            data.safe ?? 0;

        document.getElementById("suspiciousScans").textContent =
            data.suspicious ?? 0;

        document.getElementById("fakeScans").textContent =
            data.fake ?? 0;

    }

    catch (error) {

        console.error("Statistics Error:", error);

    }

}


// ==================================================
// LOAD RECENT URL HISTORY
// ==================================================

async function loadHistory() {

    const activityContainer =
        document.getElementById("recentActivity");

    try {

        const response = await fetch("/history");

        if (!response.ok) {
            throw new Error("Unable to load URL history");
        }

        const history = await response.json();

        activityContainer.innerHTML = "";

        if (!Array.isArray(history) || history.length === 0) {

            activityContainer.innerHTML = `
                <div class="empty-state">
                    <div>🔗</div>
                    <h3>No URL Checks Yet</h3>
                    <p>
                        Your checked URLs will appear here.
                        Start by checking your first website.
                    </p>
                </div>
            `;

            return;

        }

        history.slice(0, 5).forEach(function (item) {

            const row = document.createElement("div");
            row.className = "activity-row";

            const url = document.createElement("span");
            url.className = "activity-url";
            url.textContent = item.url || "-";

            const status = document.createElement("span");
            const statusText = String(item.status || "").toLowerCase();

            status.className = "status";

            if (statusText === "safe") {
                status.classList.add("safe");
            }
            else if (statusText === "suspicious") {
                status.classList.add("suspicious");
            }
            else if (statusText === "fake") {
            status.classList.add("fake");
             }
            else if (statusText === "invalid") {
            status.classList.add("invalid");
            }
            status.textContent = item.status || "-";

            const score = document.createElement("span");
            score.textContent = (item.risk_score ?? 0) + "/100";

            const date = document.createElement("span");

            date.textContent = item.checked_at
             ? new Date(item.checked_at).toLocaleString("en-IN", {
             day: "2-digit",
             month: "short",
             year: "numeric",
             hour: "2-digit",
             minute: "2-digit",
             hour12: true
             })
             : "-";
            row.append(url, status, score, date);

            activityContainer.appendChild(row);

        });

    }

    catch (error) {

        console.error("History Error:", error);

    }

}

// =====================================
// SMOOTH SCROLL FOR NAVBAR LINKS
// =====================================

document.addEventListener("DOMContentLoaded", function () {

    const navLinks = document.querySelectorAll(".nav-links a[href^='#']");

    navLinks.forEach(function (link) {

        link.addEventListener("click", function (event) {

            const targetId = this.getAttribute("href");

            if (!targetId || targetId === "#") {
                return;
            }

            const targetSection = document.querySelector(targetId);

            if (targetSection) {
                event.preventDefault();

                targetSection.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }

        });

    });

});


// ==================================================
// FEEDBACK POPUP
// ==================================================

document.addEventListener("DOMContentLoaded", function () {

    const feedbackModal = document.getElementById("feedbackModal");
    const feedbackOpenBtn = document.getElementById("feedbackOpenBtn");
    const feedbackCloseBtn = document.getElementById("feedbackCloseBtn");
    const feedbackCancelBtn = document.getElementById("feedbackCancelBtn");
    const feedbackStars = document.querySelectorAll("#feedbackStars span");
    const feedbackRating = document.getElementById("feedbackRating");
    const feedbackForm = document.getElementById("feedbackForm");

    // OPEN POPUP
    if (feedbackOpenBtn && feedbackModal) {

        feedbackOpenBtn.addEventListener("click", function () {
            feedbackModal.classList.add("show");
        });

    }

    // CLOSE POPUP
    function closeFeedbackPopup() {
        feedbackModal.classList.remove("show");
        feedbackForm.reset();
        feedbackRating.value = "0";

        feedbackStars.forEach(star => {
            star.classList.remove("active");
        });
    }

    if (feedbackCloseBtn) {
        feedbackCloseBtn.addEventListener("click", closeFeedbackPopup);
    }

    if (feedbackCancelBtn) {
        feedbackCancelBtn.addEventListener("click", closeFeedbackPopup);
    }

    // CLICK OUTSIDE TO CLOSE
    if (feedbackModal) {
        feedbackModal.addEventListener("click", function (e) {
            if (e.target === feedbackModal) {
                closeFeedbackPopup();
            }
        });
    }

    // STAR RATING
    feedbackStars.forEach(star => {

        star.addEventListener("click", function () {

            const rating = Number(this.dataset.rating);

            feedbackRating.value = rating;

            feedbackStars.forEach(item => {
                item.classList.toggle(
                    "active",
                    Number(item.dataset.rating) <= rating
                );
            });

        });

    });

   
    // SUBMIT FEEDBACK TO DATABASE
    if (feedbackForm) {

        feedbackForm.addEventListener("submit", async function (e) {

            e.preventDefault();

            const rating = Number(feedbackRating.value);
            const message = document.getElementById("feedbackMessage").value.trim();

            if (rating === 0) {
                alert("Please select a star rating.");
                return;
            }

            if (!message) {
                alert("Please enter your feedback.");
                return;
            }

            const submitButton = document.getElementById("feedbackSubmitBtn");

            submitButton.disabled = true;
            submitButton.textContent = "Submitting...";

            try {

                const response = await fetch("/submit-feedback", {

                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        rating: rating,
                        message: message
                    })

                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.detail || "Feedback submission failed.");
                }

                closeFeedbackPopup();

                Swal.fire({
                icon: "success",
                title: "Thank You!",
                text: "Your feedback has been submitted successfully.",
                confirmButtonText: "OK",
                confirmButtonColor: "#315ff4"
                });

            }

            catch (error) {

                console.error("Feedback Error:", error);
                alert(error.message);

            }

            finally {

                submitButton.disabled = false;
                submitButton.textContent = "Submit Feedback";

            }

        });

    }
});