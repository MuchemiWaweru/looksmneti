document.addEventListener("DOMContentLoaded", function () {
    const dropdowns = Array.from(document.querySelectorAll(".nav-dropdown"));
    const searchTrigger = document.querySelector(".search-trigger");
    const searchInput = document.querySelector(".search-field input");
    const galleries = Array.from(document.querySelectorAll("[data-product-card]"));
    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

    dropdowns.forEach((dropdown) => {
        dropdown.addEventListener("toggle", () => {
            if (!dropdown.open) return;
            dropdowns.forEach((otherDropdown) => {
                if (otherDropdown !== dropdown) otherDropdown.open = false;
            });
        });
    });

    document.addEventListener("click", (event) => {
        if (event.target.closest(".site-nav")) return;
        dropdowns.forEach((dropdown) => {
            dropdown.open = false;
        });
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            dropdowns.forEach((dropdown) => {
                dropdown.open = false;
            });
        }
    });

    if (searchTrigger && searchInput) {
        searchTrigger.addEventListener("click", () => {
            document.querySelector(".filter-panel").scrollIntoView({ behavior: "smooth", block: "center" });
            window.setTimeout(() => searchInput.focus(), 350);
        });
    }

    const galleryObserver = "IntersectionObserver" in window
        ? new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                entry.target.setGalleryVisible(entry.isIntersecting);
            });
        }, { rootMargin: "100px" })
        : null;

    galleries.forEach((card) => {
        const photos = Array.from(card.querySelectorAll(".product-photo"));
        if (photos.length < 2) return;

        let currentPhoto = 0;
        let intervalId;
        let isVisible = false;

        function showNextPhoto() {
            photos[currentPhoto].classList.remove("is-active");
            currentPhoto = (currentPhoto + 1) % photos.length;
            photos[currentPhoto].classList.add("is-active");
        }

        function stopGallery() {
            window.clearInterval(intervalId);
            intervalId = undefined;
        }

        function startGallery() {
            if (
                intervalId ||
                !isVisible ||
                prefersReducedMotion.matches ||
                card.matches(":hover") ||
                card.contains(document.activeElement)
            ) return;
            intervalId = window.setInterval(showNextPhoto, 2800);
        }

        card.setGalleryVisible = function (visible) {
            isVisible = visible;
            if (visible) startGallery();
            else stopGallery();
        };
        card.addEventListener("mouseenter", stopGallery);
        card.addEventListener("mouseleave", startGallery);
        card.addEventListener("focusin", stopGallery);
        card.addEventListener("focusout", startGallery);

        if (galleryObserver) galleryObserver.observe(card);
        else card.setGalleryVisible(true);
    });
});