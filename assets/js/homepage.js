(() => {
  const resume = document.querySelector('[data-home-resume]');
  if (!resume) return;

  try {
    const progress = JSON.parse(localStorage.getItem('humachlearn-course-progress') || '{}');
    if (progress && !Array.isArray(progress) && typeof progress === 'object'
      && Object.values(progress).some(value => value === true)) {
      resume.hidden = false;
    }
  } catch {}
})();
