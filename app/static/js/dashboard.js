
document.addEventListener("DOMContentLoaded", () => {

    // Display today's date
    const dateElement = document.getElementById("dash-date");

    if (dateElement) {
        const today = new Date();

        dateElement.textContent = today.toLocaleDateString("en-IN", {
            weekday: "short",
            day: "numeric",
            month: "long",
            year: "numeric"
        });
    }

    // Animate dashboard cards when they enter the viewport
    const cards = document.querySelectorAll(
        ".dash-stat-card, .dash-card, .dash-ruby-hero"
    );

    if ("IntersectionObserver" in window) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("dash-visible");
                    observer.unobserve(entry.target);
                }
            });
        }, {
            threshold: 0.12
        });

        cards.forEach((card) => observer.observe(card));
    } else {
        cards.forEach((card) => card.classList.add("dash-visible"));
    }

});
