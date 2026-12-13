
document.addEventListener("DOMContentLoaded", function () {

    const params = new URLSearchParams(window.location.search);

    // SUCCESS POPUP
    if (params.get("success") === "1") {

        Swal.fire({
            icon: "success",
            title: "Contact Details Updated!",
            text: "Your contact information has been updated successfully.",
            confirmButtonText: "OK",
            confirmButtonColor: "#2563eb"
        }).then(() => {

            window.history.replaceState(
                {},
                document.title,
                window.location.pathname
            );

        });

    }

    // PHONE ERROR POPUP
    if (params.get("error") === "phone") {

        Swal.fire({
            icon: "error",
            title: "Invalid Phone Number!",
            text: "Please enter exactly 10 digits.",
            confirmButtonText: "OK",
            confirmButtonColor: "#2563eb"
        }).then(() => {

            window.history.replaceState(
                {},
                document.title,
                window.location.pathname
            );

        });

    }

});
