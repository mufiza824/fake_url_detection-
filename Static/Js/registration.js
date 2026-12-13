
document.addEventListener("DOMContentLoaded", function () {

    // ==========================================
    // SHOW / HIDE PASSWORD
    // ==========================================

    window.togglePassword = function (id, button) {
        const password = document.getElementById(id);

        if (password.type === "password") {
            password.type = "text";
            button.textContent = "Hide";
        } else {
            password.type = "password";
            button.textContent = "Show";
        }
    };


    // ==========================================
    // REGISTRATION FORM VALIDATION
    // ==========================================

    const form = document.getElementById("registerForm");

    if (!form) return;

    form.addEventListener("submit", function (event) {

        const username =
            document.getElementById("username").value.trim();

        const mobile =
            document.getElementById("mobile").value.trim();

        const email =
            document.getElementById("email").value.trim();

        const password =
            document.getElementById("password").value;

        const confirmPassword =
            document.getElementById("confirm_password").value;

        const captcha =
            document.getElementById("captcha").value.trim();

        const captchaAnswer =
            document.getElementById("captcha_answer").value.trim();


        // USERNAME
        if (!/^[A-Za-z ]+$/.test(username)) {
            event.preventDefault();

            Swal.fire({
                icon: "error",
                title: "Invalid Username",
                text: "Username can contain only letters and spaces."
            });

            return;
        }


        // MOBILE
        if (!/^[0-9]{10}$/.test(mobile)) {
            event.preventDefault();

            Swal.fire({
                icon: "error",
                title: "Invalid Mobile Number",
                text: "Mobile number must contain exactly 10 digits."
            });

            return;
        }


        // EMAIL
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
            event.preventDefault();

            Swal.fire({
                icon: "error",
                title: "Invalid Email",
                text: "Please enter a valid email address."
            });

            return;
        }


        // PASSWORD
        const passwordPattern =
            /^(?=.*[a-zA-Z])(?=.*\d)(?=.*[^a-zA-Z\d\s]).{8,}$/;

        if (!passwordPattern.test(password)) {
            event.preventDefault();

            Swal.fire({
                icon: "error",
                title: "Invalid Password",
                text:
                    "Password must be at least 8 characters long " +
                    "with a letter, a number and a special character."
            });

            return;
        }


        // CONFIRM PASSWORD
        if (password !== confirmPassword) {
            event.preventDefault();

            Swal.fire({
                icon: "error",
                title: "Password Mismatch",
                text: "Password and Confirm Password do not match."
            });

            return;
        }


        // CAPTCHA
        if (captcha.toUpperCase() !== captchaAnswer.toUpperCase()) {
            event.preventDefault();

            Swal.fire({
                icon: "error",
                title: "Invalid CAPTCHA",
                text: "Please enter the correct CAPTCHA."
            });

            return;
        }

    });

});

document.addEventListener("DOMContentLoaded", function () {

    // =====================================
    // GET HTML ELEMENTS
    // =====================================

    const mobileInput = document.getElementById("mobile");
    const registerForm = document.getElementById("registerForm");


    // =====================================
    // MOBILE NUMBER VALIDATION
    // =====================================

    if (mobileInput) {

        mobileInput.addEventListener("input", function () {

            // Only 10 digits allowed
            this.value = this.value.replace(/\D/g, "").slice(0, 10);

        });

    }


    // =====================================
    // FORM VALIDATION
    // =====================================

    if (registerForm) {

        registerForm.addEventListener("submit", function (event) {

            const mobile = mobileInput
                ? mobileInput.value.trim()
                : "";

            if (!/^[0-9]{10}$/.test(mobile)) {

                event.preventDefault();

                Swal.fire({
                    icon: "error",
                    title: "Invalid Mobile Number",
                    text: "Please enter a valid 10-digit mobile number.",
                    confirmButtonText: "OK",
                    confirmButtonColor: "#2563eb"
                });

                return;

            }

        });

    }


    // =====================================
    // REGISTRATION SUCCESS POPUP
    // =====================================

    const params = new URLSearchParams(window.location.search);

    if (params.get("success") === "registered") {

        // Remove query parameter
        window.history.replaceState(
            {},
            document.title,
            "/register"
        );

        Swal.fire({
            icon: "success",
            title: "Registration Successful!",
            text: "Your account has been created successfully.",
            confirmButtonText: "OK",
            confirmButtonColor: "#2563eb",
            allowOutsideClick: false
        }).then(() => {

            window.location.href = "/login";

        });

    }


    // =====================================
    // REGISTRATION ERROR POPUPS
    // =====================================

    const error = params.get("error");

    const errorMessages = {

        username:
            "Username can contain only letters and spaces.",

        mobile:
            "Please enter a valid 10-digit mobile number.",

        email:
            "Please enter a valid email address.",

        password:
            "Password must be at least 8 characters with a letter, number and special character.",

        confirm:
            "Password and Confirm Password do not match.",

        captcha:
            "Please enter the correct CAPTCHA.",

        email_exists:
            "This email address is already registered.",

        mobile_exists:
            "This mobile number is already registered.",

        database:
            "Database connection failed. Please try again.",

        server:
            "Registration failed. Please try again."
    };


    if (error && errorMessages[error]) {

        window.history.replaceState(
            {},
            document.title,
            "/register"
        );

        Swal.fire({
            icon: "error",
            title: "Registration Failed!",
            text: errorMessages[error],
            confirmButtonText: "OK",
            confirmButtonColor: "#2563eb"
        });

    }

});

