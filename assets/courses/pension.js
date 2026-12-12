(() => {
  const lab = document.getElementById('credit-lab');
  if (!lab) return;
  const slider = lab.querySelector('#credit-cap');
  const plot = lab.querySelector('.plot');
  const note = lab.querySelector('.finding');

  // Separate HiGHS solves at 0, 0.005, ..., 0.050. Columns are initial funding
  // in millions of dollars and positive holdings. Initial and final cash are zero.
  const base = 9310.627859;
  const plans = [
    [9469.910779, 33], [9428.532087, 36], [9395.018185, 38],
    [9365.173373, 39], [9341.321892, 40], [9324.180646, 42],
    [9315.043474, 45], [9310.873234, 47], [base, 47], [base, 47], [base, 47]
  ];

  function draw() {
    const width = Math.max(230, plot.clientWidth);
    const height = width < 430 ? 213 : 265;
    const x = i => 51 + (width - 75) * i / 10;
    const y = cost => height - 34 - (height - 58) * cost / 160;
    const index = Math.round(slider.valueAsNumber / Number(slider.step));
    const [funding, count] = plans[index];
    const points = plans.map(([value], i) => [x(i), y(value - base)]);
    const [cx, cy] = points[index];
    const tickIndices = width < 410 ? [0, 5, 10] : [0, 2, 4, 6, 8, 10];
    plot.innerHTML = `
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" fill="var(--muted)" style="font:12px var(--mono);display:block">
        ${[0, 40, 80, 120, 160].map(v => `
          <path d="M${x(0)} ${y(v)}H${x(10)}" stroke="var(--line)"/>
          <text x="${x(0)-8}" y="${y(v)+4}" text-anchor="end">$${v}M</text>`).join('')}
        ${tickIndices.map(i => `<text x="${x(i)}" y="${height-9}" text-anchor="middle">${(i * 0.005).toFixed(3)}</text>`).join('')}
        <path d="M${cx} ${y(0)}V${cy}" stroke="var(--rust)" stroke-dasharray="4 3"/>
        <polyline points="${points.join(' ')}" stroke="var(--teal)" stroke-width="2.4" fill="none"/>
        ${points.map(([px, py]) => `<circle cx="${px}" cy="${py}" r="3.4" fill="var(--teal)"/>`).join('')}
        <circle cx="${cx}" cy="${cy}" r="6.4" stroke="white" stroke-width="2" fill="var(--rust)"/>
      </svg>`;
    lab.querySelector('output').value = slider.valueAsNumber.toFixed(3);
    const premium = funding === base ? 'no extra funding' : `an extra $${(funding-base).toFixed(2)}M`;
    note.textContent = `The plan needs ${premium}. It holds ${count} securities at a total cost of $${(funding / 1000).toFixed(3)} billion.`;
  }

  lab.querySelector('#credit-controls').hidden = false;
  slider.addEventListener('input', draw);
  draw();
  new ResizeObserver(draw).observe(plot);
})();
