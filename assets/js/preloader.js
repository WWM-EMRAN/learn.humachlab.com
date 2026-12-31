(() => {
  // Show the Linked H preloader only when a page takes noticeably longer than
  // an instant load. Once visible it stays briefly, then fades out.
  const DELAY = 800;
  const MIN_VISIBLE = 400;
  const MAX_WAIT = 2500;
  const LEAVE = 280;
  let overlay = null;

  const getOverlay = () => {
    if (overlay && overlay.isConnected) return overlay;
    overlay = document.querySelector('[data-hl-preloader]');
    return overlay;
  };

  function mountOverlay() {
    const existing = getOverlay();
    if (existing) return existing;
    const template = document.getElementById('hl-preloader-template');
    if (!template || !template.content) return null;
    const fragment = template.content.cloneNode(true);
    const node = fragment.querySelector('[data-hl-preloader]');
    if (!node) return null;
    overlay = node;
    (document.body || document.documentElement).appendChild(node);
    // Flush the hidden initial style so the fade-in transition can run.
    void node.offsetWidth;
    return node;
  }

  const now = () => (window.performance && performance.now ? performance.now() : Date.now());

  let shown = false;
  let shownAt = 0;
  let finished = false;
  let hideTimer = 0;
  let removeTimer = 0;

  function show() {
    if (finished || shown) return;
    const el = mountOverlay();
    if (!el) return;
    shown = true;
    shownAt = now();
    clearTimeout(removeTimer);
    el.classList.remove('is-leaving');
    el.removeAttribute('aria-hidden');
    el.classList.add('is-visible');
  }

  function hide(immediate) {
    if (!shown) return;
    const wait = immediate ? 0 : Math.max(0, MIN_VISIBLE - (now() - shownAt));
    clearTimeout(hideTimer);
    hideTimer = setTimeout(() => {
      const el = getOverlay();
      if (!el) return;
      el.classList.add('is-leaving');
      removeTimer = setTimeout(() => {
        el.classList.remove('is-visible', 'is-leaving');
        el.setAttribute('aria-hidden', 'true');
        shown = false;
      }, LEAVE);
    }, wait);
  }

  function finish() {
    finished = true;
    clearTimeout(delayTimer);
    if (shown) hide(false);
  }

  // Measure the delay from navigation start, so a slow server response counts
  // toward the threshold and cannot postpone the overlay further.
  const delayTimer = setTimeout(show, Math.max(0, DELAY - now()));

  if (document.readyState === 'complete') finish();
  else window.addEventListener('load', finish, { once: true });

  // Hard safety cutoff: the overlay can never trap the page.
  setTimeout(() => {
    finished = true;
    clearTimeout(delayTimer);
    if (shown) hide(true);
  }, MAX_WAIT);

  // Returning through the back/forward cache must not restore the overlay.
  window.addEventListener('pageshow', event => {
    if (!event.persisted) return;
    clearTimeout(delayTimer);
    clearTimeout(hideTimer);
    clearTimeout(removeTimer);
    finished = true;
    shown = false;
    const el = getOverlay();
    if (!el) return;
    el.classList.remove('is-visible', 'is-leaving');
    el.setAttribute('aria-hidden', 'true');
  });
})();
