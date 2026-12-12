(() => {
  const filters = document.querySelector('.course-filters');
  const cards = document.querySelectorAll('.course-card');
  const buttons = filters.querySelectorAll('button');
  for (const button of buttons) {
    button.addEventListener('click', () => {
      const show = button.dataset.show;
      for (const item of buttons) item.setAttribute('aria-pressed', String(button === item));
      for (const card of cards) card.hidden = show !== 'all' && card.dataset.type !== show;
    });
  }
  filters.hidden = false;
})();
