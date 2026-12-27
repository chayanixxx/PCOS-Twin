import * as THREE from "https://esm.sh/three@0.160.0";

import {
    GLTFLoader
} from "https://esm.sh/three@0.160.0/examples/jsm/loaders/GLTFLoader.js";

import {
    VRMLoaderPlugin
} from "https://esm.sh/@pixiv/three-vrm@3.2.0?external=three";

const MODEL_URL = "/static/models/ruby_avatar.vrm";

const activeViewers = new WeakSet();

const expressionMap = {
    happy: "happy",
    calm: "relaxed",
    relaxed: "relaxed",
    motivated: "neutral",
    confident: "neutral"
};

function showError(container, error) {
    console.error("Ruby loading error:", error);

    const loading = container.querySelector(".ruby-loading");
    const errorElement = container.querySelector(".ruby-error");

    if (loading) loading.hidden = true;
    if (errorElement) errorElement.hidden = false;
}

function updateExpression(vrm, expression) {
    if (!vrm.expressionManager) return;

    const manager = vrm.expressionManager;

    Object.values(expressionMap).forEach(name => {
        try {
            manager.setValue(name, 0);
        } catch (_) {}
    });

    const target = expressionMap[expression] || "neutral";

    try {
        manager.setValue(target, 1);
    } catch (error) {
        console.warn("Ruby expression not supported:", target);
    }
}

function applySavedAppearance(vrm, container) {
    const data = container.dataset;
    const outfitColors = {
        lavender: "#a994d9", pink: "#e98bb7", blue: "#7399e7",
        mint: "#72c9b3", burgundy: "#8b0025", cream: "#eee2cf"
    };
    const colorGroups = {
        hair: data.hairColor || "#38251f",
        skin: data.skin || "#f6d0b5",
        outfit: outfitColors[data.outfit] || outfitColors.lavender
    };
    const materials = { hair: [], skin: [], outfit: [] };
    vrm.scene.traverse(object => {
        if (!object.isMesh || !object.material) return;
        const list = Array.isArray(object.material) ? object.material : [object.material];
        list.forEach(material => {
            const name = (material.name || "").toUpperCase();
            if (name.includes("_HAIR")) materials.hair.push(material);
            if (name.includes("_SKIN")) materials.skin.push(material);
            if (name.includes("_TOPS_") || name.includes("_ONEPIECE_")) materials.outfit.push(material);
        });
    });
    Object.entries(colorGroups).forEach(([group, color]) => {
        materials[group].forEach(material => {
            if (material.color) {
                material.color.set(color);
                material.needsUpdate = true;
            }
        });
    });
    updateExpression(vrm, data.expression || "happy");
}

function applySavedRubyAppearance(container, vrm) {
    const data = container.dataset;
    const colorByMaterial = (needle, color) => {
        if (!color) return;
        vrm.scene.traverse(object => {
            if (!object.isMesh || !object.material) return;
            const materials = Array.isArray(object.material) ? object.material : [object.material];
            materials.forEach(material => {
                if (material?.color && (material.name || "").toUpperCase().includes(needle)) {
                    material.color.set(color); material.needsUpdate = true;
                }
            });
        });
    };
    colorByMaterial("_SKIN", data.skin);
    colorByMaterial("_HAIR", data.hairColor);
    const outfitColors = {lavender:"#a994d9",pink:"#e98bb7",blue:"#7399e7",mint:"#72c9b3",burgundy:"#8b0025",cream:"#eee2cf"};
    const outfitColor = outfitColors[data.outfit];
    if (outfitColor) colorByMaterial("_TOPS_", outfitColor);
    if (data.background) {
        const backgrounds = {pink:"linear-gradient(145deg,#f9e8e9,#f4dce1 65%,#f8e9e7)",cream:"linear-gradient(145deg,#fff9ed,#f4e9d8)",lavender:"linear-gradient(145deg,#f1eafa,#e5d9f2)",dark:"linear-gradient(145deg,#302631,#59404f)"};
        container.style.background = backgrounds[data.background] || backgrounds.pink;
    }
}

async function createRuby(container) {
    if (activeViewers.has(container)) return;

    activeViewers.add(container);

    let renderer;
    let animationId;
    let observer;

    try {
        const scene = new THREE.Scene();

        const camera = new THREE.PerspectiveCamera(
            30,
            1,
            0.1,
            100
        );

        const rendererOptions = {
            alpha: true,
            antialias: true,
            powerPreference: "high-performance"
        };

        renderer = new THREE.WebGLRenderer(rendererOptions);

        renderer.setPixelRatio(
            Math.min(window.devicePixelRatio || 1, 2)
        );

        renderer.outputColorSpace = THREE.SRGBColorSpace;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.15;

        container.appendChild(renderer.domElement);

        scene.add(
            new THREE.HemisphereLight(
                0xffffff,
                0xb99aa4,
                2
            )
        );

        const mainLight = new THREE.DirectionalLight(
            0xffffff,
            2.2
        );

        mainLight.position.set(2, 4, 5);
        scene.add(mainLight);

        const fillLight = new THREE.DirectionalLight(
            0xffd5df,
            1.1
        );

        fillLight.position.set(-3, 2, 2);
        scene.add(fillLight);

        const backLight = new THREE.DirectionalLight(
            0xffffff,
            1
        );

        backLight.position.set(0, 3, -3);
        scene.add(backLight);

        const loader = new GLTFLoader();

        loader.register(
            parser => new VRMLoaderPlugin(parser)
        );

        const gltf = await loader.loadAsync(MODEL_URL);

        const vrm = gltf.userData.vrm;

        if (!vrm) {
            throw new Error(
                "The file loaded, but no VRM model was found."
            );
        }

        const model = vrm.scene;
        // Relax Ruby's T-pose into a natural standing pose
const humanoid = vrm.humanoid;

if (humanoid) {
    const leftUpperArm = humanoid.getNormalizedBoneNode("leftUpperArm");
    const rightUpperArm = humanoid.getNormalizedBoneNode("rightUpperArm");

    if (leftUpperArm) {
        leftUpperArm.rotation.z = -1.15;
    }

    if (rightUpperArm) {
        rightUpperArm.rotation.z = 1.15;
    }
}

        scene.add(model);

        // Center the avatar.
        const bounds = new THREE.Box3().setFromObject(model);

        const center = bounds.getCenter(
            new THREE.Vector3()
        );

        const size = bounds.getSize(
            new THREE.Vector3()
        );

        const height = size.y || 1.5;

        model.position.x -= center.x;
        model.position.z -= center.z;
        model.position.y -= bounds.min.y;

        // Fit camera to the model.
        camera.position.set(
            0,
            height * 0.52,
            height * 2.4
        );

        camera.lookAt(
            0,
            height * 0.48,
            0
        );

        function resize() {
            const width = container.clientWidth;
            const height = container.clientHeight;

            if (!width || !height) return;

            renderer.setSize(width, height, false);

            camera.aspect = width / height;
            camera.updateProjectionMatrix();
        }

        observer = new ResizeObserver(resize);
        observer.observe(container);

        resize();

        // Apply this account's saved appearance from the server-rendered data attributes.
        applySavedAppearance(vrm, container);

        // Gentle idle movement.
        const clock = new THREE.Clock();

        function animate() {
            animationId = requestAnimationFrame(animate);

            const delta = Math.min(
                clock.getDelta(),
                0.05
            );

            vrm.update(delta);

            renderer.render(scene, camera);
        }

        const loading = container.querySelector(".ruby-loading");

        if (loading) loading.remove();

        animate();

        // Keep references for cleanup.
        container.ruby3D = {
            vrm,
            scene,
            camera,
            renderer,
            observer,
            dispose() {
                cancelAnimationFrame(animationId);
                observer.disconnect();
                renderer.dispose();
            }
        };

    } catch (error) {
        showError(container, error);

        activeViewers.delete(container);

        if (renderer) renderer.dispose();
        if (observer) observer.disconnect();
    }
}

function initializeRubyAvatars() {
    document.querySelectorAll(".ruby-avatar").forEach(container => {
        createRuby(container);
    });
}

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        initializeRubyAvatars
    );
} else {
    initializeRubyAvatars();
}