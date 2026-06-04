// ==========================
// PAGE LOADED
// ==========================
document.addEventListener("DOMContentLoaded", function () {
    console.log("Online Food Ordering System Loaded");
    initializeQuantityValidation();
    initializeDeleteConfirmation();
    initializeSearchFocus();
});
// ==========================
// QUANTITY VALIDATION
// ==========================
function initializeQuantityValidation() {
    const quantityInputs = document.querySelectorAll(
        'input[type="number"]'
    );
    quantityInputs.forEach(input => {
        input.addEventListener("change", function () {
            if (this.value < 1) {
                this.value = 1;
            }
        });
    });
}
// ==========================
// DELETE CONFIRMATION
// ==========================
function initializeDeleteConfirmation() {
    const deleteButtons = document.querySelectorAll(
        ".delete-btn"
    );
    deleteButtons.forEach(button => {
        button.addEventListener("click", function (event) {
            const confirmDelete = confirm(
                "Are you sure you want to delete this item?"
            );
            if (!confirmDelete) {
                event.preventDefault();
            }
        });
    });
}
// ==========================
// SEARCH BOX AUTO FOCUS
// ==========================
function initializeSearchFocus() {
    const searchInput = document.querySelector(
        'input[name="search"]'
    );
    if (searchInput) {
        searchInput.focus();
    }
}
// ==========================
// IMAGE FALLBACK
// ==========================
document.addEventListener("error", function (event) {
    const element = event.target;
    if (element.tagName === "IMG") {
        element.src =
            "https://via.placeholder.com/400x300?text=Food+Image";

    }
}, true);
// ==========================
// CART TOTAL PREVIEW
// ==========================
function calculateCartPreview() {
    const quantityFields = document.querySelectorAll(
        ".cart-quantity"
    );
    let totalItems = 0;
    quantityFields.forEach(field => {
        totalItems += parseInt(field.value || 0);
    });
    console.log(
        "Total Items In Cart:",
        totalItems
    );
}
// ==========================
// BUTTON LOADING STATE
// ==========================
document.addEventListener("submit", function (event) {
    const form = event.target;
    const submitButton = form.querySelector(
        'button[type="submit"]'
    );
    if (submitButton) {
        submitButton.disabled = true;
        submitButton.innerText = "Please Wait...";
    }
});
// ==========================
// BACK TO TOP BUTTON
// ==========================
const backToTopBtn = document.createElement("button");
backToTopBtn.innerHTML = "↑";
backToTopBtn.id = "backToTop";
backToTopBtn.style.position = "fixed";
backToTopBtn.style.bottom = "20px";
backToTopBtn.style.right = "20px";
backToTopBtn.style.display = "none";
backToTopBtn.style.zIndex = "9999";
backToTopBtn.className =
    "btn btn-danger rounded-circle";
document.body.appendChild(backToTopBtn);
window.addEventListener("scroll", function () {
    if (window.scrollY > 300) {
        backToTopBtn.style.display = "block";
    } else {
        backToTopBtn.style.display = "none";
    }
});
backToTopBtn.addEventListener("click", function () {
    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
});