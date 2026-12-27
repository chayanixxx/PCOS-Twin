document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("prediction-form");
    if (!form) return;

    const steps = [...document.querySelectorAll(".prediction-step")];
    const nextButton = document.getElementById("next-step");
    const previousButton = document.getElementById("previous-step");
    const submitButton = document.getElementById("submit-assessment");

    const progressFill = document.getElementById("progress-fill");
    const stepLabel = document.getElementById("step-label");
    const progressPercent = document.getElementById("progress-percent");
    const stepCounter = document.getElementById("step-counter");
    const errorBox = document.getElementById("wizard-error");

    let currentStep = 0;

    function calculateBMI() {
        const weight = parseFloat(document.getElementById("weight").value);
        const height = parseFloat(document.getElementById("height").value);
        const display = document.getElementById("bmi-value");

        if (weight > 0 && height > 0) {
            display.textContent =
                (weight / Math.pow(height / 100, 2)).toFixed(1);
        } else {
            display.textContent = "—";
        }
    }

    function calculateWHR() {
        const waist = parseFloat(document.getElementById("waist").value);
        const hip = parseFloat(document.getElementById("hip").value);
        const display = document.getElementById("whr-value");

        if (waist > 0 && hip > 0) {
            display.textContent = (waist / hip).toFixed(2);
        } else {
            display.textContent = "—";
        }
    }

    document.getElementById("weight").addEventListener("input", calculateBMI);
    document.getElementById("height").addEventListener("input", calculateBMI);
    document.getElementById("waist").addEventListener("input", calculateWHR);
    document.getElementById("hip").addEventListener("input", calculateWHR);

    function showError(message) {
        errorBox.textContent = message;
        errorBox.hidden = false;
    }

    function clearError() {
        errorBox.hidden = true;
        errorBox.textContent = "";
    }

    function validateStep() {
        const requiredFields =
            steps[currentStep].querySelectorAll("[required]");

        for (const field of requiredFields) {
            if (!field.value.trim()) {
                field.focus();
                showError("Please complete all required fields.");
                return false;
            }

            if (!field.checkValidity()) {
                field.focus();
                showError("Please enter a valid value.");
                return false;
            }
        }

        return true;
    }

    function updateWizard() {
        steps.forEach((step, index) => {
            step.classList.toggle("active", index === currentStep);
        });

        const progress = ((currentStep + 1) / steps.length) * 100;

        progressFill.style.width = progress + "%";
        stepLabel.textContent =
            `STEP ${String(currentStep + 1).padStart(2, "0")} OF 05`;

        progressPercent.textContent =
            Math.round(progress) + "% completed";

        stepCounter.textContent =
            `${currentStep + 1} / ${steps.length}`;

        previousButton.disabled = currentStep === 0;
        nextButton.hidden = currentStep === steps.length - 1;
        submitButton.hidden = currentStep !== steps.length - 1;

        document.querySelectorAll(".step-labels span")
            .forEach((label, index) => {
                label.classList.toggle("current", index === currentStep);
            });

        if (currentStep === steps.length - 1) {
            updateReview();
        }

        clearError();
    }

    function updateReview() {
        const summary = document.getElementById("review-summary");
        summary.innerHTML = "";

        const fields = [...form.querySelectorAll("input, select")];

        fields.forEach(field => {
            if (!field.name || !field.value.trim()) return;

            const item = document.createElement("div");
            item.className = "review-item";

            const label = document.createElement("span");
            label.textContent = field.name;

            const value = document.createElement("strong");

            value.textContent =
                field.tagName === "SELECT"
                    ? field.options[field.selectedIndex].text
                    : field.value;

            item.append(label, value);
            summary.appendChild(item);
        });

        if (!summary.children.length) {
            summary.textContent = "No information entered yet.";
        }
    }

    nextButton.addEventListener("click", () => {
        if (!validateStep()) return;

        if (currentStep < steps.length - 1) {
            currentStep++;
            updateWizard();
            window.scrollTo({ top: 0, behavior: "smooth" });
        }
    });

    previousButton.addEventListener("click", () => {
        if (currentStep > 0) {
            currentStep--;
            updateWizard();
            window.scrollTo({ top: 0, behavior: "smooth" });
        }
    });

    // Map HTML form names to the EXACT model feature names.
    const featureMap = {
        "Marriage Status (Yrs)": "Marraige Status (Yrs)",
        "I beta-HCG": "I beta-HCG(mIU/mL)",
        "II beta-HCG": "II beta-HCG(mIU/mL)",
        "FSH": "FSH(mIU/mL)",
        "LH": "LH(mIU/mL)",
        "TSH": "TSH (mIU/L)",
        "AMH": "AMH(ng/mL)",
        "PRL": "PRL(ng/mL)",
        "Vit D3": "Vit D3 (ng/mL)",
        "PRG": "PRG(mg/mL)",
        "RBS": "RBS(mg/dl)",
        "BP Systolic": "BP _Systolic (mmHg)",
        "BP Diastolic": "BP _Diastolic (mmHg)"
    };

    function prepareFeatures() {
        const formData = new FormData(form);
        const features = {};

        for (const [key, value] of formData.entries()) {
            if (value.trim() === "") continue;

            const modelKey = featureMap[key] || key;
            const number = Number(value);

            if (!Number.isFinite(number)) {
                throw new Error(`Invalid value for ${key}`);
            }

            features[modelKey] = number;
        }

        // Calculate derived features.
        const weight = features["Weight (Kg)"];
        const height = features["Height(Cm)"];

        if (weight > 0 && height > 0) {
            features["BMI"] =
                Number((weight / Math.pow(height / 100, 2)).toFixed(2));
        }

        const waist = features["Waist(inch)"];
        const hip = features["Hip(inch)"];

        if (waist > 0 && hip > 0) {
            features["Waist:Hip Ratio"] =
                Number((waist / hip).toFixed(4));
        }

        const fsh = features["FSH(mIU/mL)"];
        const lh = features["LH(mIU/mL)"];

        if (fsh !== undefined && lh > 0) {
            features["FSH/LH"] =
                Number((fsh / lh).toFixed(4));
        }

        return features;
    }

    // ACTUAL BACKEND SUBMISSION
    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        if (!validateStep()) return;

        clearError();

        submitButton.disabled = true;
        submitButton.textContent = "Analyzing your information...";

        try {
            const features = prepareFeatures();

            const response = await fetch("/api/run-prediction", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    features: features
                })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(
                    data.error || "Prediction could not be generated."
                );
            }

            // Prediction is now saved in the Flask session.
            window.location.href = "/result";

        } catch (error) {
            console.error("Prediction error:", error);
            showError(error.message || "Something went wrong. Please try again.");

            submitButton.disabled = false;
            submitButton.textContent = "Complete assessment ✦";
        }
    });

    calculateBMI();
    calculateWHR();
    updateWizard();
});