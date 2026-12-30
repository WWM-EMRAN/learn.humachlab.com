/* Static enhancement for the Online Course layout. */
(() => {
  document.querySelectorAll('[data-academy-filter]').forEach(toolbar => {
    const container = document.getElementById(toolbar.dataset.academyFilter);
    if (!container) return;
    const cards = [...container.children];
    const status = toolbar.querySelector('[role="status"]');
    toolbar.querySelectorAll('button[data-subject]').forEach(button => {
      button.addEventListener('click', () => {
        toolbar.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b === button)));
        let visible = 0;
        cards.forEach(card => {
          card.hidden = button.dataset.subject !== 'all' && card.dataset.subject !== button.dataset.subject;
          if (!card.hidden) visible++;
        });
        if (status) status.textContent = `Showing ${visible} of ${cards.length} learning paths`;
      });
    });
  });

  const hero = document.querySelector('[data-academy-hero]');
  if (!hero) return;
  const photo = hero.querySelector('.academy-hero-photo');
  const canvas = hero.querySelector('canvas');
  const media = hero.querySelector('.academy-hero-media');
  const context = canvas?.getContext('2d');
  if (!context) return;
  const output = hero.querySelector('[data-hero-progress]') || hero.querySelector('output');
  const meter = hero.querySelector('.academy-reveal-meter');
  const bar = meter?.querySelector('span');
  const note = hero.querySelector('[data-hero-progress-note]');
  const revealButton = hero.querySelector('.academy-reveal-button');
  const title = hero.querySelector('[data-course-title]');
  const link = hero.querySelector('[data-course-link]');
  const index = hero.querySelector('[data-course-index]');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const tip = hero.querySelector('.academy-sketch-tip');
  const PROGRESS_KEY = 'humachlearn-course-progress';
  let sketch, version = 0, previous = null, current = 'python', revealed = false;
  let cells = new Set();
  const subjects = {
    python: {title: 'Python Programming', href: 'learn/python.html', image: 'python', index: '01', prefix: 'python-programming__', total: 171},
    analytics: {title: 'Data Analytics', href: 'learn/data-analytics.html', image: 'analytics', index: '02', prefix: 'data-analytics__', total: 93},
    science: {title: 'Data Science', href: 'learn/data-science.html', image: 'science', index: '03', prefix: 'data-science__', total: 87},
    'machine-learning': {title: 'Machine Learning', href: 'learn/machine-learning.html', image: 'machine-learning', index: '04', prefix: 'machine-learning__', total: 95}
  };

  // The progress bar mirrors completed lessons from the same browser-local store
  // every course lesson writes to (`humachlearn-course-progress` in localStorage).
  function readProgress() {
    try {
      const stored = JSON.parse(localStorage.getItem(PROGRESS_KEY) || '{}');
      return stored && typeof stored === 'object' && !Array.isArray(stored) ? stored : {};
    } catch { return {}; }
  }
  function subjectProgress(subject) {
    const data = readProgress();
    const done = Object.keys(data).filter(key => key.startsWith(subject.prefix) && data[key] === true).length;
    const total = subject.total || 0;
    const pct = total ? Math.min(100, Math.round((Math.min(done, total) / total) * 100)) : 0;
    return {done: Math.min(done, total), total, pct};
  }
  function renderProgress() {
    const subject = subjects[current];
    if (!subject) return;
    const {done, total, pct} = subjectProgress(subject);
    if (output) {
      output.value = `${pct}%`;
      output.textContent = `${pct}%`;
    }
    if (bar) bar.style.width = `${pct}%`;
    if (meter) {
      meter.setAttribute('aria-valuenow', String(pct));
      meter.setAttribute('aria-valuetext', `${done} of ${total} lessons complete`);
    }
    if (note) note.textContent = `${done} of ${total} lessons complete`;
  }
  function refreshProgress() {
    renderProgress();
  }

  function setButton(label) {
    if (revealButton) revealButton.textContent = label;
  }
  function revealPhoto() {
    revealed = true;
    context.clearRect(0, 0, canvas.width, canvas.height);
    if (tip) tip.hidden = true;
    setButton('Show sketch');
  }
  function paintSketch() {
    if (!sketch?.complete || !sketch.naturalWidth) return;
    if (reduced.matches) { revealPhoto(); return; }
    const bounds = media.getBoundingClientRect();
    canvas.width = Math.max(1, Math.round(bounds.width));
    canvas.height = Math.max(1, Math.round(bounds.height));
    cells = new Set(); previous = null;
    revealed = false;
    context.globalCompositeOperation = 'source-over';
    const scale = Math.max(canvas.width / sketch.naturalWidth, canvas.height / sketch.naturalHeight);
    const width = sketch.naturalWidth * scale, height = sketch.naturalHeight * scale;
    context.drawImage(sketch, (canvas.width-width)/2, (canvas.height-height)/2, width, height);
    if (tip) tip.hidden = false;
    setButton('Reveal photograph');
  }
  function setSubject(name, initial = false) {
    const subject = subjects[name];
    if (!subject) return;
    current = name;
    const request = ++version;
    const image = initial ? 'studio' : subject.image;
    photo.src = `assets/images/academy/${image}.webp`;
    photo.alt = initial ? 'Hands-on learning and collaborative work at a laptop' : `${subject.title} learning workspace`;
    title.textContent = subject.title;
    link.href = subject.href;
    index.textContent = subject.index;
    hero.querySelectorAll('[data-hero-subject]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.heroSubject === name)));
    renderProgress();
    const next = new Image();
    next.onload = () => { if (version === request) { sketch = next; paintSketch(); } };
    next.onerror = () => { if (version === request) revealPhoto(); };
    next.src = `assets/images/academy/${image}-sketch.webp`;
  }
  function erase(event) {
    if (reduced.matches || revealed || !sketch?.complete) return;
    if (event.target.closest('button,a,.academy-now,.academy-hero-copy')) return;
    if (event.pointerType !== 'mouse' && event.buttons === 0) return;
    const bounds = media.getBoundingClientRect();
    const x = (event.clientX-bounds.left)*canvas.width/bounds.width;
    const y = (event.clientY-bounds.top)*canvas.height/bounds.height;
    const radius = Math.max(48, canvas.width * .065);
    context.globalCompositeOperation = 'destination-out';
    context.lineWidth = radius * 2;
    context.lineCap = 'round';
    context.beginPath();
    context.moveTo(previous?.x ?? x, previous?.y ?? y);
    context.lineTo(x, y);
    context.stroke();
    context.beginPath(); context.arc(x,y,radius,0,Math.PI*2); context.fill();
    previous = {x,y};
    // A bounded coverage grid avoids reading the full canvas on each pointer move.
    for (let row=0;row<20;row++) for (let col=0;col<32;col++) {
      const dx=(col+.5)*canvas.width/32-x, dy=(row+.5)*canvas.height/20-y;
      if (dx*dx+dy*dy<radius*radius) cells.add(row*32+col);
    }
    if (cells.size/640 >= .65) revealPhoto();
  }
  hero.addEventListener('pointermove', erase, {passive:true});
  hero.addEventListener('pointerleave', () => { previous = null; });
  revealButton?.addEventListener('click', () => {
    if (reduced.matches) return;
    if (revealed) paintSketch(); else revealPhoto();
  });
  hero.querySelectorAll('[data-hero-subject]').forEach(b => b.addEventListener('click', () => setSubject(b.dataset.heroSubject)));
  let resizeFrame;
  new ResizeObserver(() => {
    cancelAnimationFrame(resizeFrame);
    resizeFrame = requestAnimationFrame(() => { if (revealed) revealPhoto(); else paintSketch(); });
  }).observe(media);
  reduced.addEventListener('change', () => {
    if (revealButton) revealButton.hidden = reduced.matches;
    if (reduced.matches) revealPhoto(); else if (revealed) revealPhoto(); else paintSketch();
  });
  window.addEventListener('storage', event => { if (!event.key || event.key === PROGRESS_KEY) refreshProgress(); });
  window.addEventListener('pageshow', refreshProgress);
  window.addEventListener('focus', refreshProgress);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refreshProgress(); });
  if (reduced.matches) {
    if (tip) tip.hidden = true;
    if (revealButton) revealButton.hidden = true;
  }
  setSubject('python', true);
})();
