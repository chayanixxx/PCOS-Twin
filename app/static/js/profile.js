document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("profile-form");
    const toast = document.getElementById("save-toast");
    const fields = {
        name: document.getElementById("user-name"), email: document.getElementById("user-email"),
        age: document.getElementById("user-age"), height: document.getElementById("user-height"),
        weight: document.getElementById("user-weight"), location: document.getElementById("user-location")
    };
    const photo = document.getElementById("profile-photo");
    const photoInitial = document.getElementById("photo-initial");
    const photoUpload = document.getElementById("photo-upload");
    const themeSelect = document.getElementById("theme-select");
    const languageSelect = document.getElementById("language-select");
    let photoData = "", toastTimeout;
    function showToast(message) {
        if (!toast) return;
        toast.innerHTML = `<span>♡</span> ${message}`;
        toast.classList.add("show"); clearTimeout(toastTimeout);
        toastTimeout = setTimeout(() => toast.classList.remove("show"), 2600);
    }
    function updateInitial() {
        if (!photoInitial) return;
        const name = fields.name?.value.trim();
        photoInitial.textContent = name ? name.charAt(0).toUpperCase() : "U";
    }
    async function api(method, body) {
        const response = await fetch("/api/account-profile", {
            method, headers: {"Content-Type":"application/json"},
            credentials:"same-origin", body: body ? JSON.stringify(body) : undefined
        });
        const result = await response.json();
        if (!response.ok || !result.success) throw new Error(result.error || "Request failed");
        return result;
    }
    async function loadProfile() {
        try {
            const result = await api("GET"); const saved = result.profile || {};
            Object.entries(fields).forEach(([key,input]) => {
                if (input && saved[key] !== undefined && saved[key] !== null) input.value = saved[key];
            });
            photoData = saved.photo || "";
            if (photoData && photo) photo.innerHTML = `<img src="${photoData}" alt="Profile photo">`;
            else updateInitial();
            const prefs = saved.preferences || {};
            if (prefs.theme && themeSelect) themeSelect.value = prefs.theme;
            if (prefs.language && languageSelect) languageSelect.value = prefs.language;
            const wellness = document.getElementById("wellness-notifications");
            const prediction = document.getElementById("prediction-notifications");
            if (wellness) wellness.checked = prefs.wellnessNotifications ?? false;
            if (prediction) prediction.checked = prefs.predictionNotifications ?? false;
        } catch (error) { console.error(error); showToast("Could not load your account profile."); }
    }
    fields.name?.addEventListener("input", updateInitial);
    form?.addEventListener("submit", async event => {
        event.preventDefault();
        const payload = {};
        Object.entries(fields).forEach(([key,input]) => { if (key !== "email") payload[key] = input ? input.value.trim() : ""; });
        payload.photo = photoData;
        try { await api("POST", payload); updateInitial(); showToast("Your profile has been saved!"); }
        catch (error) { console.error(error); showToast("Could not save your profile."); }
    });
    photoUpload?.addEventListener("change", event => {
        const file = event.target.files?.[0]; if (!file) return;
        if (!file.type.startsWith("image/")) return showToast("Please choose an image.");
        if (file.size > 2 * 1024 * 1024) return showToast("Choose an image smaller than 2 MB.");
        const reader = new FileReader();
        reader.onload = async () => {
            photoData = reader.result;
            if (photo) photo.innerHTML = `<img src="${photoData}" alt="Your profile photo">`;
            try { await api("POST", {photo:photoData}); showToast("Your photo has been saved!"); }
            catch (error) { console.error(error); showToast("Photo could not be saved."); }
        };
        reader.readAsDataURL(file);
    });
    document.querySelectorAll(".sidebar-link[data-panel]").forEach(link => link.addEventListener("click", () => {
        document.querySelectorAll(".sidebar-link[data-panel]").forEach(item => item.classList.remove("active"));
        link.classList.add("active");
        document.querySelectorAll(".profile-panel").forEach(panel => panel.classList.remove("active"));
        document.getElementById(link.dataset.panel)?.classList.add("active");
    }));
    async function savePreferences() {
        const preferences = {
            theme:themeSelect?.value || "light", language:languageSelect?.value || "English",
            wellnessNotifications:document.getElementById("wellness-notifications")?.checked || false,
            predictionNotifications:document.getElementById("prediction-notifications")?.checked || false
        };
        try { await api("POST", {preferences}); showToast("Your preferences have been saved!"); }
        catch (error) { console.error(error); showToast("Could not save preferences."); }
    }
    document.getElementById("save-preferences")?.addEventListener("click", savePreferences);
    document.getElementById("save-notifications")?.addEventListener("click", savePreferences);
    loadProfile();
});
