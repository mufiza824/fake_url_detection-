
document.addEventListener("DOMContentLoaded", function () {

    const notificationList = document.getElementById("notificationList");
    const markAllRead = document.getElementById("markAllRead");

    const totalNotifications = document.getElementById("totalNotifications");
    const unreadNotifications = document.getElementById("unreadNotifications");
    const readNotifications = document.getElementById("readNotifications");

    // PAGE CHECK
    if (!notificationList) return;

    // LOAD NOTIFICATIONS
    async function loadNotifications() {

        try {

            const response = await fetch("/admin/api/notifications");

            if (!response.ok) {
                throw new Error("Unable to load notifications");
            }

            const data = await response.json();

            const notifications = data.notifications || [];

            const unread = notifications.filter(
                n => Number(n.is_read) === 0
            ).length;

            const read = notifications.length - unread;

            // UPDATE STATISTICS
            if (totalNotifications)
                totalNotifications.textContent = notifications.length;

            if (unreadNotifications)
                unreadNotifications.textContent = unread;

            if (readNotifications)
                readNotifications.textContent = read;

            // CLEAR OLD NOTIFICATIONS
            notificationList.innerHTML = "";

            // EMPTY STATE
            if (notifications.length === 0) {

                const empty = document.createElement("div");
                empty.className = "empty-notification";

                empty.innerHTML = `
                    <span>🔔</span>
                    <h3>No Notifications Yet</h3>
                    <p>Your notifications will appear here.</p>
                `;

                notificationList.appendChild(empty);
                return;
            }

            // DISPLAY NOTIFICATIONS
            notifications.forEach(function (notification) {

                const item = document.createElement("div");

                item.style.padding = "18px 20px";
                item.style.borderBottom = "1px solid #e5eaf2";
                item.style.cursor = "pointer";

                if (Number(notification.is_read) === 0) {
                    item.style.background = "#eff6ff";
                }

                const heading = document.createElement("div");

                heading.style.display = "flex";
                heading.style.justifyContent = "space-between";
                heading.style.gap = "10px";

                const title = document.createElement("strong");
                title.textContent = notification.title || "Notification";

                const status = document.createElement("small");

                status.textContent =
                    Number(notification.is_read) === 0
                    ? "Unread"
                    : "Read";

                status.style.color =
                    Number(notification.is_read) === 0
                    ? "#2563eb"
                    : "#64748b";

                heading.appendChild(title);
                heading.appendChild(status);

                const message = document.createElement("p");

                message.textContent = notification.message || "";
                message.style.margin = "9px 0";
                message.style.fontSize = "14px";

                const date = document.createElement("small");

                date.textContent = notification.created_at
                    ? new Date(notification.created_at).toLocaleString()
                    : "";

                date.style.color = "#64748b";

                item.appendChild(heading);
                item.appendChild(message);
                item.appendChild(date);

                // MARK SINGLE NOTIFICATION AS READ
                item.addEventListener("click", async function () {

                    if (Number(notification.is_read) === 0) {

                        try {

                            const readResponse = await fetch(
                                `/admin/api/notifications/${notification.id}/read`,
                                { method: "POST" }
                            );

                            if (!readResponse.ok) {
                                throw new Error("Unable to mark as read");
                            }

                            loadNotifications();

                        } catch (error) {
                            alert(error.message);
                        }
                    }

                });

                notificationList.appendChild(item);

            });

        } catch (error) {

            notificationList.textContent = error.message;
            console.error("Notification Error:", error);

        }
    }

    // MARK ALL AS READ
    if (markAllRead) {

        markAllRead.addEventListener("click", async function () {

            try {

                const response = await fetch(
                    "/admin/api/notifications/read-all",
                    { method: "POST" }
                );

                if (!response.ok) {
                    throw new Error("Unable to update notifications");
                }

                await loadNotifications();

            } catch (error) {

                alert(error.message);

            }

        });

    }

    // INITIAL LOAD
    loadNotifications();

});
