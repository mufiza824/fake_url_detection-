
// ======================================
// ADMIN PROFILE POPUP
// ======================================

document.addEventListener("DOMContentLoaded", function () {

    const profileBtn = document.getElementById("profileBtn");
    const profileOverlay = document.getElementById("profileOverlay");
    const closeProfile = document.getElementById("closeProfile");

    const profileName = document.getElementById("profileName");
    const profileInitial = document.getElementById("profileInitial");

    const popupInitial = document.getElementById("popupInitial");
    const popupUsername = document.getElementById("popupUsername");
    const popupMobile = document.getElementById("popupMobile");
    const popupEmail = document.getElementById("popupEmail");

    const editProfileBtn = document.getElementById("editProfileBtn");
    const editProfileForm = document.getElementById("editProfileForm");
    const profileDetails = document.getElementById("profileDetails");
    const profileActions = document.getElementById("profileActions");

    const editUsername = document.getElementById("editUsername");
    const editMobile = document.getElementById("editMobile");
    const editEmail = document.getElementById("editEmail");

    const cancelEditBtn = document.getElementById("cancelEditBtn");
    const profileHeading = document.getElementById("profileHeading");
    const profileSubtitle = document.getElementById("profileSubtitle");

    const changePasswordBtn = document.getElementById("changePasswordBtn");
    const changePasswordForm = document.getElementById("changePasswordForm");
    const cancelPasswordBtn = document.getElementById("cancelPasswordBtn");

    const currentPassword = document.getElementById("currentPassword");
    const newPassword = document.getElementById("newPassword");
    const confirmPassword = document.getElementById("confirmPassword");

    let currentAdmin = {};

    // UPDATE PROFILE DISPLAY
    function displayAdminProfile(admin) {

        currentAdmin = admin;

        const username = admin.username || "Administrator";
        const initial = username.charAt(0).toUpperCase();

        profileName.textContent = username;
        profileInitial.textContent = initial;

        popupInitial.textContent = initial;
        popupUsername.textContent = username;
        popupMobile.textContent = admin.mobile || "Not available";
        popupEmail.textContent = admin.email || "Not available";
    }

    // LOAD ADMIN PROFILE
    async function loadAdminProfile() {

        try {

            const response = await fetch("/admin/api/profile");

            if (response.status === 401) {
                window.location.href = "/login";
                return;
            }

            if (!response.ok) {
                throw new Error("Unable to load admin profile");
            }

            const admin = await response.json();

            displayAdminProfile(admin);

        } catch (error) {

            console.error("Admin Profile Error:", error);

            alert("Unable to load admin profile.");
        }
    }

    // SHOW PROFILE DETAILS
    function showProfileDetails() {

        profileDetails.style.display = "flex";
        profileActions.style.display = "block";
        editProfileForm.style.display = "none";

        profileHeading.textContent = "Admin Profile";
        profileSubtitle.textContent = "Your account information";
        changePasswordForm.style.display = "none";
    }

    // OPEN EDIT PROFILE FORM
    if (editProfileBtn) {

        editProfileBtn.addEventListener("click", function () {

            editUsername.value = currentAdmin.username || "";
            editMobile.value = currentAdmin.mobile || "";
            editEmail.value = currentAdmin.email || "";

            profileDetails.style.display = "none";
            profileActions.style.display = "none";
            editProfileForm.style.display = "block";

            profileHeading.textContent = "Edit Profile";
            profileSubtitle.textContent = "Update your account information";
        });
    }

    // CANCEL EDIT
    if (cancelEditBtn) {

        cancelEditBtn.addEventListener("click", function () {

            showProfileDetails();
        });
    }

    // SAVE UPDATED PROFILE
    if (editProfileForm) {

        editProfileForm.addEventListener("submit", async function (event) {

            event.preventDefault();

            const updatedAdmin = {
                username: editUsername.value.trim(),
                mobile: editMobile.value.trim(),
                email: editEmail.value.trim()
            };

            if (!updatedAdmin.username || !updatedAdmin.mobile || !updatedAdmin.email) {
                alert("Please fill all fields.");
                return;
            }

            if (!/^[0-9]{10}$/.test(updatedAdmin.mobile)) {
                alert("Enter a valid 10-digit mobile number.");
                return;
            }

            try {

                const response = await fetch("/admin/api/profile", {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(updatedAdmin)
                });

                const result = await response.json();

                if (response.status === 401) {
                    window.location.href = "/login";
                    return;
                }

                if (!response.ok) {
                    throw new Error(result.detail || "Profile update failed");
                }

                displayAdminProfile(result);

                showProfileDetails();

                Swal.fire({
                 icon: "success",
                title: "Profile Updated!",
                text: "Your profile details have been updated successfully.",
                confirmButtonColor: "#2563eb"
        });

            } catch (error) {

                console.error("Profile Update Error:", error);

                alert(error.message || "Unable to update profile.");
            }
        });
    }
    // OPEN CHANGE PASSWORD FORM
if (changePasswordBtn) {
    changePasswordBtn.addEventListener("click", function () {

        profileDetails.style.display = "none";
        profileActions.style.display = "none";
        editProfileForm.style.display = "none";
        changePasswordForm.style.display = "block";

        profileHeading.textContent = "Change Password";
        profileSubtitle.textContent = "Update your account password";

        changePasswordForm.reset();
    });
}

// CANCEL CHANGE PASSWORD
if (cancelPasswordBtn) {
    cancelPasswordBtn.addEventListener("click", function () {
        changePasswordForm.reset();
        showProfileDetails();
    });
}

// SUBMIT CHANGE PASSWORD
if (changePasswordForm) {
    changePasswordForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const current = currentPassword.value;
        const newPass = newPassword.value;
        const confirmPass = confirmPassword.value;

        if (newPass.length < 8 || newPass.length > 64) {
            alert("New password must be between 8 and 64 characters.");
            return;
        }

        if (newPass !== confirmPass) {
            alert("New password and confirm password do not match.");
            return;
        }

        if (current === newPass) {
            alert("New password must be different from current password.");
            return;
        }

        try {
            const response = await fetch("/admin/api/change-password", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    current_password: current,
                    new_password: newPass
                })
            });

            const result = await response.json();

            if (response.status === 401) {
                window.location.href = "/login";
                return;
            }

            if (!response.ok) {
                throw new Error(result.detail || "Password update failed.");
            }

            changePasswordForm.reset();
            showProfileDetails();

            if (typeof Swal !== "undefined") {
                Swal.fire({
                    icon: "success",
                    title: "Password Updated!",
                    text: "Your password has been changed successfully.",
                    confirmButtonColor: "#2563eb"
                });
            } else {
                alert("Password updated successfully!");
            }

        } catch (error) {
            if (typeof Swal !== "undefined") {
                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: error.message,
                    confirmButtonColor: "#2563eb"
                });
            } else {
                alert(error.message);
            }
        }
    });
}

    // OPEN POPUP
    if (profileBtn && profileOverlay) {

        profileBtn.addEventListener("click", function () {

            profileOverlay.classList.add("active");

            showProfileDetails();
            loadAdminProfile();
        });
    }
    // LOAD ADMIN NAME WHEN PAGE OPENS
           loadAdminProfile();

    // CLOSE POPUP
    if (closeProfile && profileOverlay) {

        closeProfile.addEventListener("click", function () {

            profileOverlay.classList.remove("active");
        });
    }

    // CLOSE OUTSIDE POPUP
    if (profileOverlay) {

        profileOverlay.addEventListener("click", function (event) {

            if (event.target === profileOverlay) {
                profileOverlay.classList.remove("active");
            }
        });
    }

    // ESCAPE KEY
    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape" && profileOverlay) {
            profileOverlay.classList.remove("active");
        }
    });

});

// SHOW / HIDE PASSWORD
function togglePassword(inputId, checkbox) {
    const passwordInput = document.getElementById(inputId);

    if (checkbox.checked) {
        passwordInput.type = "text";
    } else {
        passwordInput.type = "password";
    }
}
