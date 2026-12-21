// Distances in pixels, event times in milliseconds, angular velocities in rad/s.
const WINDOW_MS = 90;
const MAX_SPEED = 20;
const RETURN = 1.05;

export function track(pointer, event) {
  const { clientX: x, clientY: y, timeStamp: time } = event;
  const last = pointer.samples.at(-1);
  if (last && time < last.time) return [0, 0];
  pointer.samples.push({ x, y, time });
  // Discard a stationary press once a fresh pair of motion samples exists.
  while (pointer.samples.length > 2 &&
         (pointer.samples[1].time <= time - WINDOW_MS || pointer.samples[0].time < time - 2 * WINDOW_MS)) {
    pointer.samples.shift();
  }
  return last ? [(x - last.x) * pointer.scale, (y - last.y) * pointer.scale] : [0, 0];
}

export function momentum({ samples, scale }) {
  const end = samples.at(-1);
  const start = samples[0];
  const ms = end.time - start.time;
  const dx = end.x - start.x;
  const dy = end.y - start.y;
  const distance = Math.hypot(dx, dy);
  if (distance < 2 || ms <= 0 || ms > WINDOW_MS * 2) return null;
  const speed = Math.min(MAX_SPEED, distance * scale * 1000 / Math.max(ms, 12));
  // A fast flick coasts for longer. Slow positioning settles promptly.
  return { x: dy / distance, y: dx / distance, speed, duration: Math.min(2.5, 0.35 + speed * 0.15) };
}

export function poseAt(fling, elapsed) {
  const duration = fling?.duration ?? 0;
  // Integrate a cubic speed decay analytically so the path is frame-rate independent.
  const angle = fling ? fling.speed * duration / 4 * (1 - Math.max(0, 1 - elapsed / duration) ** 4) : 0;
  const t = Math.max(0, Math.min(1, (elapsed - duration) / RETURN));
  // Integrating a linear ramp from rest to normal speed gives this much idle time.
  const idleSeconds = RETURN * t * t / 2 + Math.max(0, elapsed - duration - RETURN);
  return { angle, blend: t * t * (3 - 2 * t), idleSeconds, done: t === 1 };
}
