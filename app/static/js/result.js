
document.addEventListener("DOMContentLoaded", () => {

    // Animate circular risk gauge
    const gauge = document.getElementById("risk-score");

    if (gauge) {
        let risk = Number(gauge.dataset.risk);

        if (Number.isFinite(risk)) {
            risk = Math.max(0, Math.min(100, risk));

            requestAnimationFrame(() => {
                gauge.style.setProperty(
                    "--gauge-angle",
                    `${risk * 3.6}deg`
                );
            });
        }
    }

    // Animate SHAP feature bars, if available
    document.querySelectorAll(".factor-fill").forEach(bar => {
        const value = Number(bar.dataset.value);

        if (Number.isFinite(value)) {
            const safeValue = Math.max(0, Math.min(100, value));

            requestAnimationFrame(() => {
                bar.style.width = `${safeValue}%`;
            });
        }
    });

    // Ruby's message
    const rubyMessage = document.getElementById("ruby-message");
    const positive = document.getElementById("positive-value");
    const negative = document.getElementById("negative-value");

    if (rubyMessage && positive && negative) {
        const positiveValue = Number(positive.textContent.replace("%", "").trim());
        const negativeValue = Number(negative.textContent.replace("%", "").trim());

        if (Number.isFinite(positiveValue) &&
            Number.isFinite(negativeValue)) {

            if (positiveValue > negativeValue) {
                rubyMessage.textContent =
                    "Your model result shows a higher probability for the positive class. Please discuss your health concerns with a healthcare professional. I'm here to help you understand your report. ♡";
            } else {
                rubyMessage.textContent =
                    "Your model result shows a higher probability for the negative class. Remember, a model cannot rule out PCOS. Keep looking after yourself! ♡";
            }
        }
    }

    // Print / Save as PDF
    const downloadButton = document.getElementById("download-report");

    if (downloadButton) {
        downloadButton.addEventListener("click", () => {
            window.print();
        });
    }

});
