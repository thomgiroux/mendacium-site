import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ─── tweakable params ─────────────────────────────────────
const GLB_PATH        = '/assets/opera-mask.glb';
const ROTATION_SPEED  = 0.5;    // radians/sec — full 360° Y spin
const FIT_SIZE        = 2.0;    // world units the model's largest dim maps to
// ──────────────────────────────────────────────────────────

const canvas   = document.getElementById('mask-canvas');
const stage = document.getElementById('mask-stage');
const placeholder = document.getElementById('mask-placeholder');
let modelReady = false;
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

// ─── pivot group (so auto-rotation + dragging compose cleanly) ──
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

const vertical = new THREE.Vector3(0, 1, 0);
let drag;

function animate(time) {
  const dt = Math.min(0.05, (time - (lastTime ?? time)) / 1000);
  lastTime = time;
  pivot.rotateOnWorldAxis(vertical, ROTATION_SPEED * dt);
  renderer.render(scene, camera);
  frame = requestAnimationFrame(animate);
}

function updateMotion() {
  cancelAnimationFrame(frame);
  lastTime = undefined;
  if (!modelReady) return;
  stage.classList.add('is-ready');
  canvas.removeAttribute('aria-hidden');
  canvas.tabIndex = 0;
  placeholder.setAttribute('aria-hidden', 'true');
  if (!paused && !document.hidden && !drag) frame = requestAnimationFrame(animate);
}

function turn(dx, dy) {
  const axis = new THREE.Vector3(dy, dx, 0);
  const angle = axis.length() * .01;
  if (angle) pivot.rotateOnWorldAxis(axis.normalize(), angle);
  renderer.render(scene, camera);
}
canvas.addEventListener('pointerdown', event => {
  if (!modelReady || drag || event.button !== 0 || !event.isPrimary) return;
  canvas.setPointerCapture(event.pointerId);
  drag = event;
  updateMotion();
});
canvas.addEventListener('pointermove', event => {
  if (event.pointerId !== drag?.pointerId) return;
  turn(event.clientX - drag.clientX, event.clientY - drag.clientY);
  drag = event;
});
function release(event) {
  if (!drag || (event.pointerId != null && event.pointerId !== drag.pointerId)) return;
  drag = undefined;
  updateMotion();
}
for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) canvas.addEventListener(type, release);
window.addEventListener('blur', release);
canvas.addEventListener('keydown', event => {
  const step = { ArrowLeft: [-12, 0], ArrowRight: [12, 0], ArrowUp: [0, -12], ArrowDown: [0, 12] }[event.key];
  if (step) turn(...step);
  else if (event.key === ' ') {
    if (!event.repeat) paused = !paused;
    updateMotion();
  } else return;
  event.preventDefault();
});
reducedMotion.addEventListener('change', () => {
  paused = reducedMotion.matches;
  updateMotion();
});
document.addEventListener('visibilitychange', updateMotion);
canvas.addEventListener('webglcontextlost', () => {
  modelReady = false;
  cancelAnimationFrame(frame);
  stage.classList.remove('is-ready');
  canvas.setAttribute('aria-hidden', 'true');
  canvas.removeAttribute('tabindex');
  placeholder.removeAttribute('aria-hidden');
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
