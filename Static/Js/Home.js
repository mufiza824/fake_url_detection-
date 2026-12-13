
function checkURL() {
    const input = document.getElementById("urlInput");
    const url = input.value.trim();

    if (url === "") {
        alert("Please enter a URL.");
        input.focus();
        return;
    }

    fetch("/check-url", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            url: url
        })
    })
    .then(function(response) {
        if (!response.ok) {
            throw new Error("Server error");
        }
        return response.json();
    })
    .then(function(data) {
        showResult(data);
    })
    .catch(function(error) {
        console.log(error);
        alert("Unable to check the URL. Please try again.");
    });
}

function showResult(data) {
    const result = document.getElementById("result");
    const className = data.status.toLowerCase();

    let reasonsHTML = "";

    data.reasons.forEach(function(reason) {
        reasonsHTML += "<li>" + escapeHTML(reason) + "</li>";
    });

    result.style.display = "block";

    result.innerHTML =
        '<div class="result-title ' + className + '">' +
        escapeHTML(data.status) + ' URL</div>' +
        '<div class="result-score">Risk Score: <strong>' +
        data.score + '</strong></div>' +
        '<ul class="result-list">' + reasonsHTML + '</ul>';

    result.scrollIntoView({
        behavior: "smooth",
        block: "nearest"
    });
}

function escapeHTML(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

document.getElementById("urlInput").addEventListener(
    "keypress",
    function(event) {
        if (event.key === "Enter") {
            checkURL();
        }
    }
);
