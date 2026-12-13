
document.addEventListener("DOMContentLoaded", function () {

    const overlay = document.getElementById("userProfileOverlay");
    const openButton = document.getElementById("openProfile");
    const closeButton = document.getElementById("closeUserProfile");

    const detailsSection = document.getElementById("userProfileDetails");
    const editForm = document.getElementById("editUserProfileForm");
    const passwordForm = document.getElementById("userChangePasswordForm");
    const forgotSection = document.getElementById("userForgotPasswordSection");

    let profileData = {};
    function showPopup(icon, title, message) {
    Swal.fire({
        icon: icon,
        title: title,
        text: message,
        confirmButtonText: "OK",
        confirmButtonColor: "#315ff4"
    });
}

    function showSection(section) {
        detailsSection.hidden = section !== "details";
        editForm.hidden = section !== "edit";
        passwordForm.hidden = section !== "password";
        forgotSection.hidden = section !== "forgot";
    }

    function closePopup() {
        overlay.classList.remove("active");
        document.body.classList.remove("user-profile-open");
        showSection("details");
        editForm.reset();
        passwordForm.reset();
        resetForgotForm();

        document.getElementById("editUserMessage").textContent = "";
        document.getElementById("userPasswordMessage").textContent = "";
    }

    // ======================================
    // FORGOT PASSWORD ELEMENTS
    // ======================================

    const forgotEmail = document.getElementById("forgotUserEmail");
    const otpInput = document.getElementById("forgotUserOTP");
    const otpSection = document.getElementById("userOTPSection");
    const resetForm = document.getElementById("resetUserPasswordForm");
    const forgotMessage = document.getElementById("forgotUserMessage");

    const sendOTPButton = document.getElementById("sendUserOTPBtn");
    const verifyOTPButton = document.getElementById("verifyUserOTPBtn");

    function resetForgotForm() {
        forgotEmail.value = "";
        otpInput.value = "";
        otpSection.hidden = true;
        resetForm.hidden = true;
        resetForm.reset();
        forgotMessage.textContent = "";
        sendOTPButton.disabled = false;
        sendOTPButton.textContent = "Send OTP";
        verifyOTPButton.disabled = false;
        verifyOTPButton.textContent = "Verify OTP";
    }

    // ======================================
    // OPEN PROFILE
    // ======================================

    openButton.addEventListener("click", async function (event) {
        event.preventDefault();

        overlay.classList.add("active");
        document.body.classList.add("user-profile-open");
        showSection("details");

        document.getElementById("popupUserUsername").textContent = "Loading...";
        document.getElementById("popupUserMobile").textContent = "Loading...";
        document.getElementById("popupUserEmail").textContent = "Loading...";

        try {
            const response = await fetch("/profile");

            if (response.status === 401) {
                window.location.href = "/login";
                return;
            }

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Unable to load profile.");
            }

            profileData = data;

            document.getElementById("popupUserUsername").textContent = data.username || "-";
            document.getElementById("popupUserMobile").textContent = data.mobile || "-";
            document.getElementById("popupUserEmail").textContent = data.email || "-";

            document.getElementById("userProfileName").textContent = data.username || "My Profile";
            document.getElementById("userProfileInitial").textContent =
                (data.username || "U").charAt(0).toUpperCase();

        } catch (error) {
            console.error("User Profile Error:", error);
            showPopup("error", "Profile Error", error.message);
        }
    });

    // CLOSE PROFILE
    closeButton.addEventListener("click", closePopup);

    overlay.addEventListener("click", function (event) {
        if (event.target === overlay) {
            closePopup();
        }
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && overlay.classList.contains("active")) {
            closePopup();
        }
    });

    // ======================================
    // EDIT PROFILE
    // ======================================

    document.getElementById("editUserProfileBtn").addEventListener("click", function () {
        document.getElementById("editUserUsername").value = profileData.username || "";
        document.getElementById("editUserEmail").value = profileData.email || "";
        document.getElementById("editUserMobile").value = profileData.mobile || "";
        document.getElementById("editUserMessage").textContent = "";

        showSection("edit");
    });

    const mobileInput = document.getElementById("editUserMobile");

    mobileInput.addEventListener("input", function () {
        this.value = this.value.replace(/[^0-9]/g, "").slice(0, 10);
    });

    document.getElementById("cancelUserEditBtn").addEventListener("click", function () {
        showSection("details");
    });

    editForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const username = document.getElementById("editUserUsername").value.trim();
        const email = document.getElementById("editUserEmail").value.trim();
        const mobile = mobileInput.value.trim();

        const message = document.getElementById("editUserMessage");
        const saveButton = document.getElementById("saveUserProfileBtn");

        if (!username || !email || !/^[0-9]{10}$/.test(mobile)) {
            message.textContent = "Please enter valid profile details and a 10-digit mobile number.";
            return;
        }

        saveButton.disabled = true;
        saveButton.textContent = "Saving...";

        try {
            const response = await fetch("/profile", {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ username, email, mobile })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Profile update failed.");
            }
Swal.fire({
    icon: "success",
    title: "Profile Updated!",
    text: "Your profile has been updated successfully.",
    confirmButtonText: "OK",
    confirmButtonColor: "#315ff4",
    allowOutsideClick: false,
    allowEscapeKey: false
}).then(() => {
    window.location.reload();
});
        } catch (error) {
            showPopup("error", "Update Failed", error.message);
        } finally {
            saveButton.disabled = false;
            saveButton.textContent = "Save Changes";
        }
    });

    // ======================================
    // CHANGE PASSWORD
    // ======================================

    document.getElementById("openUserPasswordBtn").addEventListener("click", function () {
        passwordForm.reset();
        document.getElementById("userPasswordMessage").textContent = "";
        showSection("password");
    });

    document.getElementById("cancelUserPasswordBtn").addEventListener("click", function () {
        showSection("details");
    });

    document.getElementById("userShowPassword").addEventListener("change", function () {
        const type = this.checked ? "text" : "password";

        document.getElementById("userCurrentPassword").type = type;
        document.getElementById("userNewPassword").type = type;
        document.getElementById("userConfirmPassword").type = type;
    });

    passwordForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const currentPassword = document.getElementById("userCurrentPassword").value;
        const newPassword = document.getElementById("userNewPassword").value;
        const confirmPassword = document.getElementById("userConfirmPassword").value;

        const message = document.getElementById("userPasswordMessage");
        const saveButton = document.getElementById("saveUserPasswordBtn");

        message.textContent = "";

        if (newPassword !== confirmPassword) {
            message.textContent = "New password and confirm password do not match.";
            return;
        }

        if (newPassword.length < 8) {
            message.textContent = "New password must contain at least 8 characters.";
            return;
        }

        saveButton.disabled = true;
        saveButton.textContent = "Updating...";

        try {
            const response = await fetch("/change-password", {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    current_password: currentPassword,
                    new_password: newPassword,
                    confirm_password: confirmPassword
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Password change failed.");
            }
showPopup("success", "Password Changed!", "Your password has been changed successfully.");
passwordForm.reset();
showSection("details");

        } catch (error) {
            showPopup("error", "Password Error", error.message);
        } finally {
            saveButton.disabled = false;
            saveButton.textContent = "Update Password";
        }
    });

    // ======================================
    // FORGOT PASSWORD
    // ======================================

    document.getElementById("userForgotPasswordBtn").addEventListener("click", function () {
        resetForgotForm();
        forgotEmail.value = profileData.email || "";
        showSection("forgot");
    });

    // SEND OTP
    sendOTPButton.addEventListener("click", async function () {

        const email = forgotEmail.value.trim()

        if (!email) {
                    showPopup("warning", "Email Required", "Please enter your registered email.");            
            return;
        }

        sendOTPButton.disabled = true;
        sendOTPButton.textContent = "Sending...";

        try {
            const response = await fetch("/forgot-password/send-otp", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ email })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Unable to send OTP.");
            }

            showPopup("success", "OTP Sent!", data.message || "OTP sent successfully.");
            otpSection.hidden = false;

        } catch (error) {
            showPopup("error", "OTP Error", error.message);
        } finally {
            sendOTPButton.disabled = false;
            sendOTPButton.textContent = "Send OTP";
        }
    });

    // VERIFY OTP
    verifyOTPButton.addEventListener("click", async function () {

        const email = forgotEmail.value.trim();
        const otp = otpInput.value.trim();

        forgotMessage.textContent = "";

        if (!/^[0-9]{6}$/.test(otp)) {
            showPopup("warning", "Invalid OTP", "Please enter a valid 6-digit OTP.");
            return;
        }

        verifyOTPButton.disabled = true;
        verifyOTPButton.textContent = "Verifying...";

        try {
            const response = await fetch("/forgot-password/verify-otp", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ email, otp })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "OTP verification failed.");
            }

            showPopup("success", "OTP Verified!", data.message || "OTP verified successfully.");
            resetForm.hidden = false;
            otpInput.disabled = true;
            verifyOTPButton.disabled = true;

        } catch (error) {
            forgotMessage.textContent = error.message;
            verifyOTPButton.disabled = false;
        } finally {
            verifyOTPButton.textContent = "Verify OTP";
        }
    });

    // RESET PASSWORD
    resetForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const email = forgotEmail.value.trim();
        const newPassword = document.getElementById("forgotNewPassword").value;
        const confirmPassword = document.getElementById("forgotConfirmPassword").value;

        forgotMessage.textContent = "";

        if (newPassword.length < 8) {
            showPopup("warning", "Password Mismatch", "New password and confirm password do not match.");
            return;
        }

        if (newPassword !== confirmPassword) {
            forgotMessage.textContent = "Passwords do not match.";
            return;
        }

        const resetButton = resetForm.querySelector('button[type="submit"]');
        resetButton.disabled = true;
        resetButton.textContent = "Resetting...";

        try {
            const response = await fetch("/forgot-password/reset-password", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email,
                    new_password: newPassword,
                    confirm_password: confirmPassword
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Password reset failed.");
            }

            showPopup("success", "Password Reset!", "Your password has been reset successfully. Please login with your new password.");

            resetForgotForm();
            passwordForm.reset();
            showSection("details");

        } catch (error) {
            showPopup("error", "Reset Failed", error.message);
        } finally {
            resetButton.disabled = false;
            resetButton.textContent = "Reset Password";
        }
    });

    // BACK TO CHANGE PASSWORD
    document.getElementById("backToUserPasswordBtn").addEventListener("click", function () {
        resetForgotForm();
        showSection("password");
    });

});
