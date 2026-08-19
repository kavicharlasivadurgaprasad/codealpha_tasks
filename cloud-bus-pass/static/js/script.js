document.addEventListener("DOMContentLoaded", function () {

    console.log("Cloud Bus Pass System loaded successfully.");

    /* =========================================
       FORM SUBMISSION
       ========================================= */

    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {

        form.addEventListener("submit", function () {

            const button =
                form.querySelector("button[type='submit']");

            if (button) {
                button.disabled = true;
                button.innerText = "Processing...";
            }

        });

    });


    /* =========================================
       DELETE / REJECT CONFIRMATION
       ========================================= */

    const dangerButtons =
        document.querySelectorAll(".confirm-action");

    dangerButtons.forEach(function (button) {

        button.addEventListener("click", function (event) {

            const message =
                button.dataset.message ||
                "Are you sure you want to continue?";

            if (!confirm(message)) {
                event.preventDefault();
            }

        });

    });


    /* =========================================
       AUTO HIDE ALERTS
       ========================================= */

    const alerts =
        document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {

        setTimeout(function () {

            alert.style.opacity = "0";
            alert.style.transition = "opacity 0.5s";

            setTimeout(function () {
                alert.style.display = "none";
            }, 500);

        }, 5000);

    });

});
