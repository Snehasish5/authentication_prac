// auth.js

document.addEventListener("DOMContentLoaded", () => {
    const forms = document.querySelectorAll("form");
    const inputs = document.querySelectorAll("input");

    /* ---------- Input Focus Animation ---------- */
    inputs.forEach(input => {
        input.addEventListener("focus", () => {
            input.style.boxShadow = "0 0 0 2px rgba(255, 235, 153, 0.7)";
        });

        input.addEventListener("blur", () => {
            input.style.boxShadow = "none";
        });
    });

    /* ---------- Form Validation ---------- */
    forms.forEach(form => {
        form.addEventListener("submit", (e) => {
            const email = form.querySelector("input[type='email']");
            const password = form.querySelector("input[type='password']");

            if (!email.value.trim() || !password.value.trim()) {
                e.preventDefault();
                showMessage(form, "All fields are required");
                return;
            }

            if (!validateEmail(email.value)) {
                e.preventDefault();
                showMessage(form, "Please enter a valid email address");
                return;
            }

            if (password.value.length < 6) {
                e.preventDefault();
                showMessage(form, "Password must be at least 6 characters");
                return;
            }
        });
    });
});

/* ---------- Helpers ---------- */

function validateEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function showMessage(form, message) {
    let alertBox = form.querySelector(".error");

    if (!alertBox) {
        alertBox = document.createElement("div");
        alertBox.className = "error";
        form.prepend(alertBox);
    }

    alertBox.textContent = message;

    setTimeout(() => {
        alertBox.remove();
    }, 3000);
}
