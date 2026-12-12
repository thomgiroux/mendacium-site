const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

function loadMask() {
  if (!reducedMotion.matches) {
    import('/assets/mask.bundle.js').catch(() => {
      // The original logo stays visible if WebGL or the model is unavailable.
    });
  }
}

// Let the static logo and navigation render before loading the optional 3D effect.
if (document.readyState === 'complete') {
  loadMask();
} else {
  window.addEventListener('load', loadMask, { once: true });
}
