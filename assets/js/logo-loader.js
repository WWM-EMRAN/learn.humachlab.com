(() => {
  // HumachLearn uses one stable mark everywhere: the Linked H mark from the header
  // (two interlocking loops — ink for the human, forest for the machine — joined by an orange learning link).
  // Keep the tab icon (and any legacy brand-mark images) aligned with it instead of rotating old logos.
  const script = [...document.scripts].find(s => s.src.includes('/assets/js/logo-loader.js'));
  const root = script ? script.src.replace(/assets\/js\/logo-loader\.js.*$/, '') : '';
  const icon = root + 'assets/icons/humachlearn.svg';
  document.documentElement.dataset.logo = 'academy-linked-h';
  const fav = document.querySelector('link[rel="icon"]');
  if (fav) fav.href = icon;
  document.querySelectorAll('.brand-mark img').forEach(img => { img.src = icon; });
})();
