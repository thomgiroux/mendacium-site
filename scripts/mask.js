import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ─── tweakable params ─────────────────────────────────────
const GLB_PATH        = '/assets/opera-mask.glb';
const ROTATION_SPEED  = 0.5;    // radians/sec — full 360° Y spin
const PARALLAX_LERP   = 0.05;   // cursor follow smoothing
const PARALLAX_TILT   = 0.28;   // max tilt toward cursor (radians)
const FIT_SIZE        = 2.0;    // world units the model's largest dim maps to
// ──────────────────────────────────────────────────────────

const canvas   = document.getElementById('mask-canvas');
const stage = document.getElementById('mask-stage');
const placeholder = document.getElementById('mask-placeholder');
let modelReady = false;
const motion = document.getElementById('mask-motion');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
let paused = reducedMotion.matches;
let frame = 0;
let lastTime;

// ─── scene / camera / renderer ───────────────────────────
const scene = new THREE.Scene();
scene.background = null;                 // transparent → page's #000 shows through

const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 100);
camera.position.set(0, 0, 5);

const renderer = new THREE.WebGLRenderer({
  canvas, antialias: true, alpha: true,
  powerPreference: 'low-power'
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;

// ─── environment (so PBR metal/roughness doesn't render black) ──
const pmrem = new THREE.PMREMGenerator(renderer);
const room = new RoomEnvironment();
const envRT = pmrem.fromScene(room, 0.04);
room.dispose();
pmrem.dispose();
scene.environment = envRT.texture;

// ─── lighting: ambient + directional, dramatic on dark bg ──
const ambient = new THREE.AmbientLight(0xffffff, 0.25);
scene.add(ambient);

// key — strong directional from upper right
const key = new THREE.DirectionalLight(0xfff1d6, 2.6);
key.position.set(3, 4, 3);
scene.add(key);

// fill — soft, cool, from the left
const fill = new THREE.DirectionalLight(0xc6d4e8, 0.7);
fill.position.set(-3, 0.5, 2);
scene.add(fill);

// rim — warm backlight to separate the silhouette from black
const rim = new THREE.DirectionalLight(0xffd9a8, 0.9);
rim.position.set(-1, 1, -3);
scene.add(rim);

// ─── pivot group (so auto-rotation + parallax compose cleanly) ──
const pivot = new THREE.Group();
scene.add(pivot);

// ─── load model ──────────────────────────────────────────
const loader = new GLTFLoader();
loader.load(
  GLB_PATH,
  (gltf) => {
    const model = gltf.scene;

    // center on origin and scale to a consistent size
    const box = new THREE.Box3().setFromObject(model);
    const size = new THREE.Vector3();
    const center = new THREE.Vector3();
    box.getSize(size);
    box.getCenter(center);

    const maxDim = Math.max(size.x, size.y, size.z) || 1;
    const scale = FIT_SIZE / maxDim;
    model.scale.setScalar(scale);

    // re-evaluate center after scaling and offset so model sits at origin
    model.position.set(
      -center.x * scale,
      -center.y * scale,
      -center.z * scale
    );

    pivot.add(model);
    modelReady = true;
    renderer.render(scene, camera);
    updateMotion();
  },
  undefined,
  (err) => {
    console.error('[mendacium] failed to load GLB:', err);
    // Keep the logo visible if the model cannot load.
  }
);

// ─── interaction: smooth cursor parallax ─────────────────
const targetTilt  = { x: 0, y: 0 };
const currentTilt = { x: 0, y: 0 };

window.addEventListener('mousemove', (e) => {
  const nx = (e.clientX / window.innerWidth)  * 2 - 1;
  const ny = (e.clientY / window.innerHeight) * 2 - 1;
  targetTilt.y = nx * PARALLAX_TILT;
  targetTilt.x = -ny * PARALLAX_TILT * 0.5;
});

// ─── render loop ─────────────────────────────────────────
function animate(now) {
  const dt = Math.min((now - (lastTime ?? now)) / 1000, 0.05);
  lastTime = now;

  pivot.rotation.y += ROTATION_SPEED * dt;
  currentTilt.x += (targetTilt.x - currentTilt.x) * PARALLAX_LERP;
  currentTilt.y += (targetTilt.y - currentTilt.y) * PARALLAX_LERP;
  pivot.rotation.x = currentTilt.x;
  pivot.position.x = currentTilt.y * 0.15;

  renderer.render(scene, camera);
  frame = requestAnimationFrame(animate);
}

function updateMotion() {
  cancelAnimationFrame(frame);
  lastTime = undefined;
  if (!modelReady) return;

  if (reducedMotion.matches) {
    stage.classList.remove('is-ready');
    canvas.setAttribute('aria-hidden', 'true');
    placeholder.removeAttribute('aria-hidden');
    motion.hidden = true;
    return;
  }

  if (!stage.classList.contains('is-ready')) {
    stage.classList.add('is-ready');
    canvas.removeAttribute('aria-hidden');
    placeholder.setAttribute('aria-hidden', 'true');
  }

  motion.hidden = false;
  motion.textContent = paused ? 'Resume mask animation' : 'Pause mask animation';
  if (!paused && !document.hidden) frame = requestAnimationFrame(animate);
}

motion.addEventListener('click', () => {
  paused = !paused;
  updateMotion();
});
reducedMotion.addEventListener('change', updateMotion);
document.addEventListener('visibilitychange', updateMotion);
canvas.addEventListener('webglcontextlost', () => {
  modelReady = false;
  cancelAnimationFrame(frame);
  stage.classList.remove('is-ready');
  canvas.setAttribute('aria-hidden', 'true');
  placeholder.removeAttribute('aria-hidden');
  motion.hidden = true;
});

// ─── responsive ──────────────────────────────────────────
function resize() {
  const rect = canvas.getBoundingClientRect();
  const w = rect.width, h = rect.height;
  if (!w || !h) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  if (modelReady && !renderer.getContext().isContextLost()) renderer.render(scene, camera);
}
window.addEventListener('resize', resize);

resize();
