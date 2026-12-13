
document.addEventListener("DOMContentLoaded", function () {

    // =====================================
    // SHOW / HIDE PASSWORD
    // =====================================

    const toggleButton = document.getElementById("togglePassword");
    const passwordInput = document.getElementById("password");

    if (toggleButton && passwordInput) {
        toggleButton.addEventListener("click", function () {

            if
            (passwordInput.type === "password") {
                passwordInput.type = "text";
                toggleButton.textContent = "Hide";
            } else {
                passwordInput.type = "password";
                toggleButton.textContent = "Show";
            }

        });

    }


    // =====================================
    // LOGIN ERROR POPUPS
    // =====================================

    const params = new URLSearchParams(window.location.search);
    const error = params.get("error");
    const errorMessages = {

        email: "No account found with this email address.",
        password: "Incorrect password. Please try again.",
        invalid: "Invalid email or password.",
        database: "Database connection failed. Please try again.",
        server: "Something went wrong. Please try again."

    };
    if (error && errorMessages[error]) {

        window.history.replaceState(
            {},
            document.title,
            "/login"
        );

        Swal.fire({
            icon: "error",
            title: "Login Failed!",
            text: errorMessages[error],
            confirmButtonText: "OK",
            confirmButtonColor: "#2563eb"
        });

    }

});
