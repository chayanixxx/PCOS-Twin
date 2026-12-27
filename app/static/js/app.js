/* ============================================================
   PCOS-TWIN · RUBY
   Main frontend JavaScript
============================================================ */

"use strict";


/* ============================================================
   SMALL HELPERS
============================================================ */

function $(selector, parent = document) {
    return parent.querySelector(selector);
}


function $$(selector, parent = document) {
    return Array.from(
        parent.querySelectorAll(selector)
    );
}


function getNumber(value) {

    if (
        value === null ||
        value === undefined ||
        value === ""
    ) {
        return null;
    }

    const number = Number(value);

    if (!Number.isFinite(number)) {
        return null;
    }

    return number;
}


function formatNumber(value, decimals = 2) {

    const number = getNumber(value);

    if (number === null) {
        return "—";
    }

    return number.toFixed(decimals);
}


/* ============================================================
   RUBY AVATAR
============================================================ */

function getRubyAvatars() {

    return $$(".ruby-avatar");

}


function animateRuby() {

    getRubyAvatars().forEach((ruby) => {

        ruby.classList.remove(
            "ruby-jump"
        );

        void ruby.offsetWidth;

        ruby.classList.add(
            "ruby-jump"
        );

    });

}


function updateRubyAppearance(
    property,
    value
) {

    getRubyAvatars().forEach((ruby) => {

        ruby.dataset[property] = value;

    });

    animateRuby();

}


/* ============================================================
   CUSTOMIZE RUBY
============================================================ */

function setupCustomization() {

    const groups =
        $$("[data-choice-group]");

    if (!groups.length) {
        return;
    }


    groups.forEach((group) => {

        const groupName =
            group.dataset.choiceGroup;

        const buttons =
            $$("button[data-value]", group);


        const hiddenInput =
            document.getElementById(
                `${groupName}-value`
            );


        let currentValue =
            hiddenInput
                ? hiddenInput.value
                : null;


        function selectButton(
            button
        ) {

            buttons.forEach((item) => {

                item.classList.remove(
                    "selected",
                    "active"
                );

            });


            button.classList.add(
                "selected",
                "active"
            );


            const value =
                button.dataset.value;


            if (hiddenInput) {

                hiddenInput.value =
                    value;

            }


            updateRubyAppearance(
                groupName,
                value
            );

        }


        buttons.forEach((button) => {

            button.addEventListener(
                "click",
                () => {

                    selectButton(
                        button
                    );

                }
            );

        });


        if (currentValue) {

            const initial =
                buttons.find(
                    button =>
                        button.dataset.value ===
                        currentValue
                );


            if (initial) {

                selectButton(
                    initial
                );

            }

        }

    });

}


/* ============================================================
   PROFILE FORM
============================================================ */

let currentStep = 0;


function getWizardSteps() {

    return $$(".wizard-step");

}


function getWizardDots() {

    return $("#wizard-dots");

}


function updateWizard() {

    const steps =
        getWizardSteps();


    if (!steps.length) {
        return;
    }


    if (currentStep < 0) {
        currentStep = 0;
    }


    if (currentStep >= steps.length) {

        currentStep =
            steps.length - 1;

    }


    steps.forEach(
        (step, index) => {

            step.classList.toggle(
                "active",
                index === currentStep
            );

        }
    );


    const label =
        $("#step-label");


    if (label) {

        label.textContent =
            `Step ${currentStep + 1} of ${steps.length}`;

    }


    const progress =
        $("#step-progress");


    if (progress) {

        const percentage =
            ((currentStep + 1) / steps.length) * 100;

        progress.style.width =
            `${percentage}%`;

    }


    const previous =
        $("#prev-step");


    if (previous) {

        previous.disabled =
            currentStep === 0;

    }


    const next =
        $("#next-step");


    const save =
        $("#save-profile");


    const isLast =
        currentStep ===
        steps.length - 1;


    if (next) {

        next.hidden =
            isLast;

    }


    if (save) {

        save.hidden =
            !isLast;

    }


    updateWizardDots();

}


function updateWizardDots() {

    const container =
        getWizardDots();


    const steps =
        getWizardSteps();


    if (
        !container ||
        !steps.length
    ) {

        return;

    }


    container.innerHTML = "";


    steps.forEach(
        (_, index) => {

            const dot =
                document.createElement(
                    "span"
                );


            if (
                index === currentStep
            ) {

                dot.classList.add(
                    "active"
                );

            }


            container.appendChild(
                dot
            );

        }
    );

}


/* ============================================================
   PROFILE FIELD COLLECTION
============================================================ */

function collectProfileData() {

    const data = {};


    $$(
        "[data-model-name]"
    ).forEach((element) => {

        const modelName =
            element.dataset.modelName;


        if (!modelName) {
            return;
        }


        /* Normal text/number inputs */

        if (
            element.tagName === "INPUT"
        ) {

            if (
                element.type ===
                "number" ||
                element.type ===
                "text"
            ) {

                const value =
                    element.value.trim();


                if (value !== "") {

                    data[modelName] =
                        value;

                }

            }

        }


        /* Segmented controls */

        if (
            element.classList.contains(
                "segmented"
            )
        ) {

            const selected =
                $(
                    "button.selected",
                    element
                );


            if (selected) {

                data[modelName] =
                    selected.dataset.value;

            }

        }


        /* Blood group */

        if (
            element.classList.contains(
                "blood-grid"
            )
        ) {

            const selected =
                $(
                    "button.selected",
                    element
                );


            if (selected) {

                data[modelName] =
                    selected.dataset.value;

            }

        }

    });


    return data;

}


/* ============================================================
   SAVE PROFILE TO LOCAL SESSION
============================================================ */

function saveProfileInputsLocally() {

    const data =
        collectProfileData();


    try {

        localStorage.setItem(
            "pcosTwinProfileDraft",
            JSON.stringify(data)
        );

    } catch (error) {

        console.warn(
            "Could not save draft:",
            error
        );

    }

}


function restoreProfileDraft() {

    let saved = null;


    try {

        saved =
            localStorage.getItem(
                "pcosTwinProfileDraft"
            );

    } catch (error) {

        return;

    }


    if (!saved) {
        return;
    }


    try {

        const data =
            JSON.parse(saved);


        Object.entries(data).forEach(
            ([name, value]) => {

                const input =
                    document.querySelector(
                        `input[data-model-name="${CSS.escape(name)}"]`
                    );


                if (input) {

                    input.value =
                        value;

                    return;

                }


                const container =
                    document.querySelector(
                        `[data-model-name="${CSS.escape(name)}"].segmented`
                    );


                if (container) {

                    const button =
                        container.querySelector(
                            `button[data-value="${CSS.escape(String(value))}"]`
                        );


                    if (button) {

                        button.click();

                    }

                    return;

                }


                const blood =
                    document.querySelector(
                        `[data-model-name="${CSS.escape(name)}"].blood-grid`
                    );


                if (blood) {

                    const button =
                        blood.querySelector(
                            `button[data-value="${CSS.escape(String(value))}"]`
                        );


                    if (button) {

                        button.click();

                    }

                }

            }
        );


        updateCalculatedFields();

    } catch (error) {

        console.warn(
            "Could not restore profile draft:",
            error
        );

    }

}


/* ============================================================
   REQUIRED FIELD VALIDATION
============================================================ */

function validateCurrentStep() {

    const steps =
        getWizardSteps();


    if (!steps.length) {
        return true;
    }


    const step =
        steps[currentStep];


    if (!step) {
        return true;
    }


    const required =
        $$(
            "[data-required='true']",
            step
        );


    for (
        const input of required
    ) {

        if (
            !input.value.trim()
        ) {

            input.classList.add(
                "input-error"
            );


            input.focus();


            showFormError(
                "Please fill the required fields before continuing."
            );


            return false;

        }


        input.classList.remove(
            "input-error"
        );

    }


    /* Cycle selection */

    const cycle =
        $(
            "[data-model-name='Cycle(R/I)']",
            step
        );


    if (cycle) {

        const selected =
            $(
                "button.selected",
                cycle
            );


        if (!selected) {

            showFormError(
                "Please choose Regular or Irregular."
            );


            return false;

        }

    }


    return true;

}


/* ============================================================
   FORM ERROR
============================================================ */

function showFormError(
    message
) {

    const error =
        $("#profile-error");


    if (!error) {
        return;
    }


    error.textContent =
        message;


    error.hidden =
        false;


    error.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });

}


function clearFormError() {

    const error =
        $("#profile-error");


    if (error) {

        error.hidden =
            true;

        error.textContent =
            "";

    }

}


/* ============================================================
   PROFILE WIZARD SETUP
============================================================ */

function setupProfileWizard() {

    const form =
        $("#profile-form");


    if (!form) {
        return;
    }


    currentStep = 0;


    updateWizard();


    restoreProfileDraft();


    const next =
        $("#next-step");


    if (next) {

        next.addEventListener(
            "click",
            () => {

                clearFormError();


                if (
                    !validateCurrentStep()
                ) {

                    return;

                }


                saveProfileInputsLocally();


                currentStep++;


                updateWizard();


                window.scrollTo({
                    top: 0,
                    behavior: "smooth"
                });

            }
        );

    }


    const previous =
        $("#prev-step");


    if (previous) {

        previous.addEventListener(
            "click",
            () => {

                clearFormError();


                if (
                    currentStep <= 0
                ) {

                    return;

                }


                saveProfileInputsLocally();


                currentStep--;


                updateWizard();


                window.scrollTo({
                    top: 0,
                    behavior: "smooth"
                });

            }
        );

    }


    form.addEventListener(
        "input",
        () => {

            updateCalculatedFields();

            saveProfileInputsLocally();

        }
    );


    form.addEventListener(
        "change",
        () => {

            updateCalculatedFields();

            saveProfileInputsLocally();

        }
    );


    setupSegmentedControls();

    setupBloodGroups();

    updateCalculatedFields();


    form.addEventListener(
        "submit",
        submitProfile
    );

}


/* ============================================================
   YES / NO + REGULAR / IRREGULAR
============================================================ */

function setupSegmentedControls() {

    $$(".segmented").forEach(
        (container) => {

            const buttons =
                $$(
                    "button[data-value]",
                    container
                );


            buttons.forEach(
                (button) => {

                    button.addEventListener(
                        "click",
                        () => {

                            buttons.forEach(
                                (item) => {

                                    item.classList.remove(
                                        "selected",
                                        "active"
                                    );

                                }
                            );


                            button.classList.add(
                                "selected",
                                "active"
                            );


                            clearFormError();


                            saveProfileInputsLocally();

                        }
                    );

                }
            );

        }
    );

}


/* ============================================================
   BLOOD GROUP BUTTONS
============================================================ */

function setupBloodGroups() {

    $$(".blood-grid").forEach(
        (grid) => {

            const buttons =
                $$(
                    "button[data-value]",
                    grid
                );


            buttons.forEach(
                (button) => {

                    button.addEventListener(
                        "click",
                        () => {

                            buttons.forEach(
                                (item) => {

                                    item.classList.remove(
                                        "selected",
                                        "active"
                                    );

                                }
                            );


                            button.classList.add(
                                "selected",
                                "active"
                            );


                            saveProfileInputsLocally();

                        }
                    );

                }
            );

        }
    );

}


/* ============================================================
   CALCULATED FIELDS
============================================================ */

function getNumberFromModelName(
    modelName
) {

    const input =
        document.querySelector(
            `input[data-model-name="${CSS.escape(modelName)}"]`
        );


    if (!input) {
        return null;
    }


    return getNumber(
        input.value
    );

}


function setCalculated(
    modelName,
    value
) {

    const field =
        document.querySelector(
            `[data-field-name="${CSS.escape(modelName)}"]`
        );


    if (!field) {
        return;
    }


    const valueElement =
        $("strong", field);


    if (!valueElement) {
        return;
    }


    if (
        value === null ||
        !Number.isFinite(value)
    ) {

        valueElement.textContent =
            "—";

        return;

    }


    valueElement.textContent =
        value.toFixed(2);

}


function updateCalculatedFields() {

    /* ========================================================
       BMI
    ======================================================== */

    const weight =
        getNumberFromModelName(
            "Weight (Kg)"
        );


    const height =
        getNumberFromModelName(
            "Height(Cm)"
        );


    let bmi = null;


    if (
        weight !== null &&
        height !== null &&
        height > 0
    ) {

        bmi =
            weight /
            (
                (height / 100) ** 2
            );

    }


    setCalculated(
        "BMI",
        bmi
    );


    const bmiDisplay =
        $("#bmi-display");


    const bmiCard =
        $(".bmi-result");


    if (
        bmiDisplay &&
        bmi !== null &&
        Number.isFinite(bmi)
    ) {

        const oldValue =
            bmiDisplay.textContent;


        bmiDisplay.textContent =
            bmi.toFixed(2);


        if (
            oldValue !==
            bmiDisplay.textContent
        ) {

            if (bmiCard) {

                bmiCard.classList.remove(
                    "bmi-updated"
                );


                void bmiCard.offsetWidth;


                bmiCard.classList.add(
                    "bmi-updated"
                );

            }

        }

    } else if (bmiDisplay) {

        bmiDisplay.textContent =
            "—";

    }


    /* ========================================================
       FSH / LH
    ======================================================== */

    const fsh =
        getNumberFromModelName(
            "FSH(mIU/mL)"
        );


    const lh =
        getNumberFromModelName(
            "LH(mIU/mL)"
        );


    let fshLh = null;


    if (
        fsh !== null &&
        lh !== null &&
        lh !== 0
    ) {

        fshLh =
            fsh / lh;

    }


    setCalculated(
        "FSH/LH",
        fshLh
    );


    /* ========================================================
       WAIST / HIP
    ======================================================== */

    const waist =
        getNumberFromModelName(
            "Waist(inch)"
        );


    const hip =
        getNumberFromModelName(
            "Hip(inch)"
        );


    let whr = null;


    if (
        waist !== null &&
        hip !== null &&
        hip !== 0
    ) {

        whr =
            waist / hip;

    }


    setCalculated(
        "Waist:Hip Ratio",
        whr
    );

}


/* ============================================================
   SUBMIT PROFILE
============================================================ */

async function submitProfile(
    event
) {

    event.preventDefault();


    clearFormError();


    if (
        !validateCurrentStep()
    ) {

        return;

    }


    const button =
        $("#save-profile");


    if (button) {

        button.disabled =
            true;

        button.dataset.originalText =
            button.innerHTML;

        button.innerHTML =
            "Creating Ruby... ✨";

    }


    const data =
        collectProfileData();


    try {

        const response =
            await fetch(
                "/api/predict",
                {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({
                            features: data
                        })

                }
            );


        const result =
            await response.json();


        if (
            !response.ok ||
            !result.success
        ) {

            throw new Error(
                result.error ||
                "Unable to create your prediction."
            );

        }


        try {

            localStorage.removeItem(
                "pcosTwinProfileDraft"
            );

        } catch (error) {

            console.warn(
                "Could not clear local draft:",
                error
            );

        }


        window.location.href =
            "/dashboard";


    } catch (error) {

        console.error(
            error
        );


        showFormError(
            error.message ||
            "Something went wrong. Please try again."
        );


        if (button) {

            button.disabled =
                false;

            button.innerHTML =
                button.dataset.originalText ||
                "Create my Twin ✨";

        }

    }

}


/* ============================================================
   PREDICTION PAGE
============================================================ */

function setupPredictionPage() {

    const button =
        $("#run-prediction");


    if (!button) {
        return;
    }


    const message =
        $("#prediction-message");


    button.addEventListener(
        "click",
        async () => {

            button.disabled =
                true;


            button.innerHTML =
                "Ruby is thinking... ✨";


            if (message) {

                message.hidden =
                    true;

            }


            try {

                const response =
                    await fetch(
                        "/api/run-prediction",
                        {
                            method: "POST"
                        }
                    );


                const data =
                    await response.json();


                if (
                    !response.ok ||
                    !data.success
                ) {

                    throw new Error(
                        data.error ||
                        "Prediction failed."
                    );

                }


                window.location.reload();


            } catch (error) {

                console.error(
                    error
                );


                if (message) {

                    message.hidden =
                        false;

                    message.textContent =
                        error.message;

                }


                button.disabled =
                    false;

                button.innerHTML =
                    "Calculate my estimate →";

            }

        }
    );

}


/* ============================================================
   SHAP EXPLANATION
============================================================ */

function setupSHAP() {

    const list =
        $("#shap-list");


    const loading =
        $("#shap-loading");


    const errorBox =
        $("#shap-error");


    if (!list) {
        return;
    }


    loadSHAP(
        list,
        loading,
        errorBox
    );

}


async function loadSHAP(
    list,
    loading,
    errorBox
) {

    try {

        if (loading) {

            loading.hidden =
                false;

        }


        if (errorBox) {

            errorBox.hidden =
                true;

        }


        const response =
            await fetch(
                "/api/shap"
            );


        const data =
            await response.json();


        if (
            !response.ok ||
            !data.success
        ) {

            throw new Error(
                data.error ||
                "Unable to load SHAP explanation."
            );

        }


        const explanations =
            data.explanations ||
            data.shap_values ||
            [];


        renderSHAP(
            list,
            explanations
        );


    } catch (error) {

        console.error(
            error
        );


        if (errorBox) {

            errorBox.hidden =
                false;

            errorBox.textContent =
                error.message;

        }

    } finally {

        if (loading) {

            loading.hidden =
                true;

        }

    }

}


function renderSHAP(
    container,
    explanations
) {

    container.innerHTML = "";


    if (
        !explanations ||
        !explanations.length
    ) {

        container.innerHTML = `
            <div class="empty-history">
                <h3>No explanation available.</h3>
                <p>Run a prediction first.</p>
            </div>
        `;

        return;

    }


    const top =
        explanations.slice(
            0,
            12
        );


    const maximum =
        Math.max(
            ...top.map(
                item =>
                    Math.abs(
                        Number(
                            item.contribution
                        )
                    )
            ),
            0.000001
        );


    top.forEach(
        (item) => {

            const contribution =
                Number(
                    item.contribution
                );


            const absolute =
                Math.abs(
                    contribution
                );


            const percentage =
                Math.min(
                    100,
                    (
                        absolute /
                        maximum
                    ) * 100
                );


            const direction =
                contribution >= 0
                    ? "toward"
                    : "away";


            const sign =
                contribution >= 0
                    ? "+"
                    : "";


            const row =
                document.createElement(
                    "div"
                );


            row.className =
                "shap-row";


            row.innerHTML = `

                <div class="shap-row-top">

                    <div>

                        <strong>
                            ${escapeHTML(
                                item.name ||
                                item.feature ||
                                "Feature"
                            )}
                        </strong>

                        <small>
                            value:
                            ${formatNumber(
                                item.value,
                                2
                            )}
                        </small>

                    </div>

                    <b class="shap-number ${direction}">
                        ${sign}${contribution.toFixed(3)}
                    </b>

                </div>


                <div class="shap-bar">

                    <span
                        class="${direction}"
                        style="width:${percentage}%"
                    ></span>

                </div>


                <div class="shap-direction">

                    ${
                        contribution >= 0
                        ? "Pushed the model toward the PCOS-positive class"
                        : "Pushed the model away from the PCOS-positive class"
                    }

                </div>

            `;


            container.appendChild(
                row
            );

        }
    );

}


/* ============================================================
   TWIN LAB
============================================================ */

const twinChanges = {};


function setupTwinLab() {

    const segments =
        $$(".lab-segment");


    if (!segments.length) {
        return;
    }


    segments.forEach(
        (segment) => {

            const feature =
                segment.dataset.feature;


            const buttons =
                $$(
                    "button[data-value]",
                    segment
                );


            buttons.forEach(
                (button) => {

                    button.addEventListener(
                        "click",
                        () => {

                            buttons.forEach(
                                (item) => {

                                    item.classList.remove(
                                        "selected",
                                        "active"
                                    );

                                }
                            );


                            button.classList.add(
                                "selected",
                                "active"
                            );


                            twinChanges[
                                feature
                            ] =
                                Number(
                                    button.dataset.value
                                );

                        }
                    );

                }
            );

        }
    );


    const run =
        $("#run-scenario");


    if (run) {

        run.addEventListener(
            "click",
            runTwinScenario
        );

    }

}


async function runTwinScenario() {

    const button =
        $("#run-scenario");


    const risk =
        $("#scenario-risk");


    const category =
        $("#scenario-category");


    const message =
        $("#scenario-message");


    if (button) {

        button.disabled =
            true;

        button.innerHTML =
            "Ruby is simulating... ✨";

    }


    try {

        const response =
            await fetch(
                "/api/twin-lab",
                {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({
                            changes:
                                twinChanges
                        })

                }
            );


        const data =
            await response.json();


        if (
            !response.ok ||
            !data.success
        ) {

            throw new Error(
                data.error ||
                "Twin simulation failed."
            );

        }


        const after =
            data.after;


        const before =
            data.before;


        if (risk) {

            risk.textContent =
                `${after.risk_probability}%`;

        }


        if (category) {

            category.textContent =
                after.risk_category;

        }


        if (message) {

            const difference =
                Number(
                    data.difference
                );


            let comparison;


            if (difference > 0) {

                comparison =
                    `The scenario estimate is ${Math.abs(difference).toFixed(2)} percentage points higher than the current estimate.`;

            } else if (
                difference < 0
            ) {

                comparison =
                    `The scenario estimate is ${Math.abs(difference).toFixed(2)} percentage points lower than the current estimate.`;

            } else {

                comparison =
                    "The scenario estimate is unchanged.";

            }


            message.innerHTML = `

                Current estimate:
                <strong>
                    ${before.risk_probability}%
                </strong>

                <br>

                Scenario estimate:
                <strong>
                    ${after.risk_probability}%
                </strong>

                <br><br>

                ${comparison}

            `;

        }


        animateRuby();


    } catch (error) {

        console.error(
            error
        );


        if (message) {

            message.textContent =
                error.message;

        }


    } finally {

        if (button) {

            button.disabled =
                false;

            button.innerHTML =
                "Run Twin simulation <span>→</span>";

        }

    }

}


/* ============================================================
   WELLNESS
============================================================ */

function setupWellness() {

    const button =
        $("#save-wellness");


    if (!button) {
        return;
    }


    const fields = {

        sleep:
            $("#sleep"),

        water:
            $("#water"),

        exercise:
            $("#exercise"),

        yoga:
            $("#yoga"),

        protein:
            $("#protein"),

        fiber:
            $("#fiber"),

        fat:
            $("#fat"),

    };


    loadExistingWellness(
        fields
    );


    button.addEventListener(
        "click",
        async () => {

            const payload = {};


            Object.entries(
                fields
            ).forEach(
                ([key, input]) => {

                    if (input) {

                        payload[key] =
                            input.value;

                    }

                }
            );


            button.disabled =
                true;


            button.innerHTML =
                "Saving...";


            try {

                const response =
                    await fetch(
                        "/api/wellness",
                        {

                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body:
                                JSON.stringify(
                                    payload
                                )

                        }
                    );


                const data =
                    await response.json();


                if (
                    !response.ok ||
                    !data.success
                ) {

                    throw new Error(
                        data.error ||
                        "Could not save wellness state."
                    );

                }


                const message =
                    $("#wellness-message");


                if (message) {

                    message.textContent =
                        "Saved ✨ Ruby's Twin state is updated.";

                    message.classList.add(
                        "visible"
                    );

                }


                animateRuby();


            } catch (error) {

                console.error(
                    error
                );


                const message =
                    $("#wellness-message");


                if (message) {

                    message.textContent =
                        error.message;

                    message.classList.add(
                        "visible"
                    );

                }

            } finally {

                button.disabled =
                    false;

                button.innerHTML =
                    "Save today's Twin state <span>→</span>";

            }

        }
    );

}


async function loadExistingWellness(
    fields
) {

    try {

        const response =
            await fetch(
                "/api/wellness"
            );


        if (!response.ok) {
            return;
        }


        const data =
            await response.json();


        if (
            !data.success ||
            !data.wellness
        ) {

            return;

        }


        Object.entries(
            fields
        ).forEach(
            ([key, input]) => {

                if (
                    input &&
                    data.wellness[key] !==
                    null &&
                    data.wellness[key] !==
                    undefined
                ) {

                    input.value =
                        data.wellness[key];

                }

            }
        );


    } catch (error) {

        console.warn(
            "Could not load wellness:",
            error
        );

    }

}


/* ============================================================
   GENERAL BUTTON RIPPLE
============================================================ */

function setupButtonEffects() {

    $$(
        "button, .hero-button, .secondary-button"
    ).forEach(
        (button) => {

            button.addEventListener(
                "click",
                () => {

                    button.classList.add(
                        "button-click"
                    );


                    setTimeout(
                        () => {

                            button.classList.remove(
                                "button-click"
                            );

                        },
                        300
                    );

                }
            );

        }
    );

}


/* ============================================================
   SMOOTH PAGE ENTRANCE
============================================================ */

function setupPageEntrance() {

    document.body.classList.add(
        "page-ready"
    );

}


/* ============================================================
   HTML ESCAPE
============================================================ */

function escapeHTML(
    value
) {

    const text =
        String(
            value ??
            ""
        );


    return text
        .replace(
            /&/g,
            "&amp;"
        )
        .replace(
            /</g,
            "&lt;"
        )
        .replace(
            />/g,
            "&gt;"
        )
        .replace(
            /"/g,
            "&quot;"
        )
        .replace(
            /'/g,
            "&#039;"
        );

}


/* ============================================================
   START APPLICATION
============================================================ */

document.addEventListener(
    "DOMContentLoaded",
    () => {

        setupPageEntrance();

        setupCustomization();

        setupProfileWizard();

        setupPredictionPage();

        setupSHAP();

        setupTwinLab();

        setupWellness();

        setupButtonEffects();

    }
);