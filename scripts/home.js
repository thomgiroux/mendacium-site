function loadMask() {
  import('/assets/mask.bundle.js').catch(() => {
    // Keep the static logo when WebGL is unavailable.
  });
}
if (document.readyState === 'complete') loadMask();
else window.addEventListener('load', loadMask, { once: true });
