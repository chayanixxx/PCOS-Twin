import * as THREE from "https://esm.sh/three@0.160.0";
import { GLTFLoader } from "https://esm.sh/three@0.160.0/examples/jsm/loaders/GLTFLoader.js";
import { VRMLoaderPlugin } from "https://esm.sh/@pixiv/three-vrm@3.2.0?external=three";

/* =====================================================
   RUBY STUDIO — MODEL-SPECIFIC VERSION
===================================================== */

const MODEL_URL = "/static/models/ruby_avatar.vrm";

const state = {
    hair: "long",
    hairColor: document.getElementById("hair-color-value")?.value || "#38251f",
    outfit: document.getElementById("outfit-value")?.value || "lavender",
    skin: document.getElementById("skin-tone-value")?.value || "#f6d0b5",
    makeup: document.getElementById("makeup-value")?.value || "natural",
    earrings: document.getElementById("earrings-value")?.value || "pearl",
    expression: document.getElementById("expression-value")?.value || "happy",
    background: document.getElementById("background-value")?.value || "pink",
    pose: document.getElementById("pose-value")?.value || "normal"
};

const COLORS = {
    outfit: {
        lavender: "#a994d9",
        pink: "#e98bb7",
        blue: "#7399e7",
        mint: "#72c9b3",
        burgundy: "#8b0025",
        cream: "#eee2cf"
    },

    background: {
        pink: "linear-gradient(145deg,#f9e8e9,#f4dce1 65%,#f8e9e7)",
        cream: "linear-gradient(145deg,#fff9ed,#f4e9d8)",
        lavender: "linear-gradient(145deg,#f1eafa,#e5d9f2)",
        dark: "linear-gradient(145deg,#302631,#59404f)"
    }
};


const MAKEUP_TINTS = {
    natural: { tint: "#ffffff", strength: 0.0,  faceBoost: 0.0,  emissive: "#000000", emissiveIntensity: 0.0 },
    blush:   { tint: "#ff5c8a", strength: 0.25, faceBoost: 0.45, emissive: "#ff4d7d", emissiveIntensity: 0.18 },
    glam:    { tint: "#d91e5b", strength: 0.35, faceBoost: 0.60, emissive: "#e02165", emissiveIntensity: 0.28 }
};

const INPUT_IDS = {
    hair: "hair-value",
    outfit: "outfit-value",
    makeup: "makeup-value",
    earrings: "earrings-value",
    expression: "expression-value",
    skin: "skin-tone-value",
    hairColor: "hair-color-value",
    background: "background-value",
    pose: "pose-value"
};

let scene;
let camera;
let renderer;
let vrm;
let ruby;
let clock;
let animationId;
let resizeObserver;

let modelHeight = 1.5;
let targetRotation = 0;

let accessoryGroup = null;

let materials = {
    hair: [],
    skin: [],
    outfit: [],
    face: [],
    shoes: []
};

const viewer = document.getElementById("ruby-viewer");
const stage = document.getElementById("avatar-stage");
const loading = document.getElementById("model-loading");
const errorBox = document.getElementById("model-error");

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

/* =====================================================
   FORM INPUTS
===================================================== */

function setHiddenValue(name, value) {
    const id = INPUT_IDS[name];
    const input = id ? document.getElementById(id) : null;
    if (input) input.value = value;
}

function selectButton(button) {
    const group = button.closest(".choice-grid, .skin-swatches");
    if (!group) return;

    $$("button", group).forEach(item => item.classList.remove("selected"));
    button.classList.add("selected");
}

function selectCategory(category) {
    $$(".category-btn").forEach(button => {
        button.classList.toggle("active", button.dataset.category === category);
    });

    $$(".option-group").forEach(panel => {
        panel.classList.toggle("active", panel.dataset.panel === category);
    });
}

/* =====================================================
   MATERIAL DISCOVERY
===================================================== */

function discoverMaterials() {
    materials = {
        hair: [],
        skin: [],
        outfit: [],
        face: [],
        shoes: []
    };

    const seen = new Set();

    ruby.traverse(object => {
        if (!object.isMesh || !object.material) return;

        const list = Array.isArray(object.material)
            ? object.material
            : [object.material];

        list.forEach(material => {
            if (!material || !material.color || seen.has(material)) return;
            seen.add(material);

            const name = (material.name || "").toUpperCase();
            const record = { material, name, mesh: object.name };

            if (name.includes("_HAIR")) materials.hair.push(record);
            if (name.includes("_SKIN")) materials.skin.push(record);
            if (name.includes("_FACE") && !name.includes("_EYE")) materials.face.push(record);
            if (name.includes("_TOPS_") || name.includes("_ONEPIECE_")) materials.outfit.push(record);
            if (name.includes("_SHOES_")) materials.shoes.push(record);
            
        });
    });

    window.rubyMaterials = materials;
}

/* =====================================================
   MATERIAL COLOUR CHANGES
===================================================== */

function recolor(group, color, label) {
    if (!group || !group.length) {
        console.warn(label + " material not found.");
        return false;
    }

    const newColor = new THREE.Color(color);

    group.forEach(record => {
        record.material.color.copy(newColor);
        record.material.needsUpdate = true;
    });

    return true;
}

function renderSkinAndMakeup() {
    const baseColor = new THREE.Color(state.skin);
    const preset = MAKEUP_TINTS[state.makeup] || MAKEUP_TINTS.natural;
    const tintColor = new THREE.Color(preset.tint);
    const emissiveColor = new THREE.Color(preset.emissive);

    const skinColor = baseColor.clone().lerp(tintColor, preset.strength);
    recolor(materials.skin, skinColor, "Skin");

    if (materials.face.length) {
        const faceColor = baseColor.clone().lerp(tintColor, preset.faceBoost);
        materials.face.forEach(record => {
            record.material.color.copy(faceColor);
            if ("emissive" in record.material) {
                record.material.emissive.copy(emissiveColor);
                record.material.emissiveIntensity = preset.emissiveIntensity;
            }
            record.material.needsUpdate = true;
        });
    }

    console.log("Applied makeup:", state.makeup, {
        skinCount: materials.skin.length,
        faceCount: materials.face.length
    });
}

function applySkinColor(color) {
    state.skin = color;
    setHiddenValue("skin", color);
    renderSkinAndMakeup();
}

function applyMakeup(value) {
    state.makeup = value;
    setHiddenValue("makeup", value);
    renderSkinAndMakeup();
}

function applyHairColor(color) {
    state.hairColor = color;
    setHiddenValue("hairColor", color);
    recolor(materials.hair, color, "Hair");
}

function applyOutfit(value) {
    state.outfit = value;
    setHiddenValue("outfit", value);

    const color = COLORS.outfit[value];
    if (color) recolor(materials.outfit, color, "Outfit");
}

/* =====================================================
   EXPRESSIONS
===================================================== */

function applyExpression(value) {
    state.expression = value;
    setHiddenValue("expression", value);

    if (!vrm?.expressionManager) return;

    const manager = vrm.expressionManager;

    const expressionMap = {
        happy: "happy",
        relaxed: "relaxed",
        confident: "neutral"
    };

    const allExpressions = [
        "happy", "angry", "sad", "relaxed", "surprised",
        "neutral", "blink", "blinkLeft", "blinkRight"
    ];

    allExpressions.forEach(name => {
        try { manager.setValue(name, 0); } catch (_) {}
    });

    const target = expressionMap[value] || "happy";
    try { manager.setValue(target, 1); } catch (_) {}
}

/* =====================================================
   EARRINGS
===================================================== */

function removeEarrings() {
    if (accessoryGroup && accessoryGroup.parent) {
        accessoryGroup.parent.remove(accessoryGroup);
    }
    accessoryGroup = null;
}

function createEarrings() {
    removeEarrings();
    if (state.earrings === "none") return;

    const head = vrm?.humanoid?.getNormalizedBoneNode("head");
    if (!head) return;

    accessoryGroup = new THREE.Group();
    accessoryGroup.name = "RubyAccessories";

    const isPearl = state.earrings === "pearl";
    const material = new THREE.MeshStandardMaterial({
        color: isPearl ? "#fff1dc" : "#d6a34b",
        metalness: isPearl ? 0.12 : 0.8,
        roughness: isPearl ? 0.2 : 0.28
    });

    const x = modelHeight * 0.075;
    const y = modelHeight * 0.025;
    const z = modelHeight * 0.055;

    [[-x, y, z], [x, y, z]].forEach(position => {
        const mesh = isPearl
            ? new THREE.Mesh(new THREE.SphereGeometry(modelHeight * 0.012, 24, 24), material)
            : new THREE.Mesh(new THREE.TorusGeometry(modelHeight * 0.014, modelHeight * 0.003, 12, 32), material);

        if (!isPearl) mesh.rotation.x = Math.PI / 2;
        mesh.position.set(position[0], position[1], position[2]);
        accessoryGroup.add(mesh);
    });

    head.add(accessoryGroup);
}

function applyEarrings(value) {
    state.earrings = value;
    setHiddenValue("earrings", value);
    if (vrm) createEarrings();
}

/* =====================================================
   BACKGROUND & POSE
===================================================== */

function applyBackground(value) {
    state.background = value;
    setHiddenValue("background", value);

    if (stage) {
        stage.style.background = COLORS.background[value] || COLORS.background.pink;
    }

    const preview = $(".preview-avatar");
    if (preview) {
        const colors = {
            pink: "#e9c2cc",
            cream: "#f4e9d8",
            lavender: "#e5d9f2",
            dark: "#59404f"
        };
        preview.style.background = colors[value] || colors.pink;
    }
}

function applyPose(value) {
    state.pose = value;
    setHiddenValue("pose", value);

    const rotations = { normal: 0, left: 0.45, right: -0.45 };
    targetRotation = rotations[value] ?? 0;
}

/* =====================================================
   CONTROL EVENTS
===================================================== */

function setupControls() {
    $$(".category-btn").forEach(button => {
        button.addEventListener("click", () => selectCategory(button.dataset.category));
    });

    $$("[data-skin]").forEach(button => {
        button.addEventListener("click", () => {
            selectButton(button);
            applySkinColor(button.dataset.skin);
        });
    });

    $$("[data-hair-color]").forEach(button => {
        button.addEventListener("click", () => {
            selectButton(button);
            applyHairColor(button.dataset.hairColor);
        });
    });

    $$("[data-outfit]").forEach(button => {
        button.addEventListener("click", () => {
            selectButton(button);
            applyOutfit(button.dataset.outfit);
        });
    });

    $$("[data-expression]").forEach(button => {
        button.addEventListener("click", () => {
            selectButton(button);
            applyExpression(button.dataset.expression);
        });
    });

    $$("[data-makeup]").forEach(button => {
        button.addEventListener("click", () => {
            selectButton(button);
            applyMakeup(button.dataset.makeup);
        });
    });

    $$("[data-earrings]").forEach(button => {
        button.addEventListener("click", () => {
            selectButton(button);
            applyEarrings(button.dataset.earrings);
        });
    });

    $$("[data-background]").forEach(button => {
        button.addEventListener("click", () => {
            selectButton(button);
            applyBackground(button.dataset.background);
        });
    });

    $$("[data-pose]").forEach(button => {
        button.addEventListener("click", () => {
            selectButton(button);
            applyPose(button.dataset.pose);
        });
    });
}

/* =====================================================
   VIEWER RESIZE & ANIMATION
===================================================== */

function resizeViewer() {
    if (!renderer || !camera || !viewer) return;
    const width = viewer.clientWidth;
    const height = viewer.clientHeight;
    if (!width || !height) return;

    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
}

function animate() {
    animationId = requestAnimationFrame(animate);
    const delta = Math.min(clock.getDelta(), 0.05);
    vrm.update(delta);
    ruby.rotation.y += (targetRotation - ruby.rotation.y) * 0.07;
    renderer.render(scene, camera);
}

/* =====================================================
   MODEL LOADING
===================================================== */

async function loadRuby() {
    try {
        if (loading) loading.hidden = false;
        if (errorBox) errorBox.hidden = true;

        scene = new THREE.Scene();
        camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);

        renderer = new THREE.WebGLRenderer({
            alpha: true,
            antialias: true,
            powerPreference: "high-performance"
        });

        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
        renderer.outputColorSpace = THREE.SRGBColorSpace;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.15;
        viewer.appendChild(renderer.domElement);

        scene.add(new THREE.HemisphereLight(0xffffff, 0xb99aa4, 2));

        const mainLight = new THREE.DirectionalLight(0xffffff, 2.2);
        mainLight.position.set(2, 4, 5);
        scene.add(mainLight);

        const fillLight = new THREE.DirectionalLight(0xffd5df, 1.1);
        fillLight.position.set(-3, 2, 2);
        scene.add(fillLight);

        const loader = new GLTFLoader();
        loader.register(parser => new VRMLoaderPlugin(parser));

        const gltf = await loader.loadAsync(MODEL_URL);
        vrm = gltf.userData.vrm;
        if (!vrm) throw new Error("Invalid VRM model.");

        ruby = vrm.scene;
        scene.add(ruby);

        const leftArm = vrm.humanoid?.getNormalizedBoneNode("leftUpperArm");
        const rightArm = vrm.humanoid?.getNormalizedBoneNode("rightUpperArm");
        if (leftArm) leftArm.rotation.z = -1.15;
        if (rightArm) rightArm.rotation.z = 1.15;

        ruby.updateMatrixWorld(true);
        const bounds = new THREE.Box3().setFromObject(ruby);
        const center = bounds.getCenter(new THREE.Vector3());
        const size = bounds.getSize(new THREE.Vector3());

        modelHeight = size.y || 1.5;
        ruby.position.x -= center.x;
        ruby.position.z -= center.z;
        ruby.position.y -= bounds.min.y;

        camera.position.set(0, modelHeight * 0.52, modelHeight * 2.4);
        camera.lookAt(0, modelHeight * 0.48, 0);

        discoverMaterials();

        resizeObserver = new ResizeObserver(resizeViewer);
        resizeObserver.observe(viewer);
        resizeViewer();

        // Apply saved customization
        applySkinColor(state.skin);
        applyHairColor(state.hairColor);
        applyOutfit(state.outfit);
        applyExpression(state.expression);
        applyBackground(state.background);
        applyEarrings(state.earrings);
        applyPose(state.pose);

        if (loading) loading.hidden = true;
        if (errorBox) errorBox.hidden = true;

        clock = new THREE.Clock();
        animate();
    } catch (error) {
        console.error("Ruby loading failed:", error);
        if (loading) loading.hidden = true;
        if (errorBox) errorBox.hidden = false;
    }
}

/* =====================================================
   START & CLEANUP
===================================================== */

function initialize() {
    Object.entries(INPUT_IDS).forEach(([key, id]) => {
        const input = document.getElementById(id);
        if (input && input.value !== "") state[key] = input.value;
    });
    state.hair = "long";
    setHiddenValue("hair", "long");

    if (!viewer) return;

    setupControls();

    const selectedAttrs = {
        outfit: "data-outfit",
        makeup: "data-makeup",
        earrings: "data-earrings",
        expression: "data-expression",
        skin: "data-skin",
        hairColor: "data-hair-color",
        background: "data-background",
        pose: "data-pose"
    };

    Object.entries(selectedAttrs).forEach(([key, attr]) => {
        const button = document.querySelector(`[${attr}="${CSS.escape(state[key])}"]`);
        if (button) selectButton(button);
    });

    loadRuby();
}

initialize();

window.addEventListener("beforeunload", () => {
    if (animationId) cancelAnimationFrame(animationId);
    if (resizeObserver) resizeObserver.disconnect();
    removeEarrings();
    if (renderer) renderer.dispose();
});