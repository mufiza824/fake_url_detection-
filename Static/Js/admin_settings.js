
document.addEventListener("DOMContentLoaded", function () {

    const saveButton = document.getElementById("saveSettings");

    saveButton.addEventListener("click", async function () {

        const settings = {
            theme: document.getElementById("theme").value,
            language: document.getElementById("language").value,
            feedback_notifications:
                document.getElementById("feedbackNotifications").checked,

            user_notifications:
                document.getElementById("userNotifications").checked
        };

        try {

            saveButton.disabled = true;
            saveButton.textContent = "Saving...";

            const response = await fetch("/admin/api/settings", {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(settings)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Unable to save settings");
            }

            if (typeof Swal !== "undefined") {

                await Swal.fire({
                    icon: "success",
                    title: "Settings Updated!",
                    text: "Your Theme, Language and Notification settings have been saved successfully.",
                    confirmButtonText: "OK"
                });

            } else {

                alert("All settings updated successfully.");

            }

            // Apply saved language and refresh Admin Panel
            if (typeof window.applyAdminLanguage === "function") {
                window.applyAdminLanguage(settings.language);
            } else {
                window.location.reload();
            }

        } catch (error) {

            if (typeof Swal !== "undefined") {
                Swal.fire({
                    icon: "error",
                    title: "Error",
                    text: error.message
                });
            } else {
                alert(error.message);
            }

        } finally {

            saveButton.disabled = false;
            saveButton.textContent = "Save Settings";

        }

    });

});
