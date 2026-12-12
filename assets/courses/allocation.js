(() => {
  const lab = document.getElementById('wealth-lab');
  if (!lab) return;
  const buttons = [...lab.querySelectorAll('button')];
  const plot = lab.querySelector('.plot');
  const finding = lab.querySelector('.finding');

  // Rerun of the CFRM 507 policy. NumPy RandomState seeds 42 (10,000
  // scenarios for the Bellman recursion) and 202612 (100,000 new paths).
  // Each row contains year-zero wealth followed by annual quantiles in $M.
  const scenarios = [
    {
      reached: 18904,
      low: [40,38.68,39.96,41.81,44.30,47.21,50.81,54.33,57.88,61.73,65.49],
      median: [40,42.93,46.45,50.20,54.32,58.86,63.99,69.17,74.51,80.08,85.93],
      high: [40,47.82,52.88,57.95,63.66,69.84,76.78,83.95,91.37,98.95,107.08]
    },
    {
      reached: 29135,
      low: [44,43.61,45.30,47.46,50.22,53.46,57.37,61.15,65.03,69.04,73.19],
      median: [44,47.00,50.42,54.15,58.35,63.02,68.36,73.80,79.34,85.23,91.24],
      high: [44,50.71,56.02,61.46,67.53,74.05,81.38,88.88,96.68,104.88,113.66]
    },
    {
      reached: 44146,
      low: [48,47.55,49.33,51.64,54.57,57.97,61.97,66.00,70.09,74.26,78.83],
      median: [48,51.25,54.85,58.76,63.19,68.09,73.67,79.36,85.16,91.27,97.56],
      high: [48,55.29,61.01,66.80,73.24,80.21,88.18,96.70,105.73,115.46,125.36]
    },
    {
      reached: 59077,
      low: [52,51.49,53.37,55.77,58.82,62.33,66.44,70.57,74.79,79.17,83.82],
      median: [52,55.49,59.30,63.41,68.02,73.11,78.93,84.84,90.92,97.25,103.88],
      high: [52,59.87,66.12,72.66,80.22,88.54,97.91,107.63,117.50,127.68,138.75]
    }
  ];

  let selected = 2;
  function draw() {
    const width = Math.max(230, plot.clientWidth);
    const height = width < 430 ? 218 : 275;
    const {low, median, high} = scenarios[selected];
    const x = year => 50 + (width - 79) * year / 10;
    const y = value => height - 32 - (height - 54) * (value - 20) / 120;
    const point = (v, i) => [x(i), y(v)];
    const band = low.map(point).concat(high.map(point).reverse());
    const ticks = width < 430 ? [0, 5, 10] : [0, 2, 4, 6, 8, 10];
    plot.innerHTML = `
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" fill="var(--muted)" style="font:12px var(--mono);display:block">
        ${[20, 40, 60, 80, 100, 120, 140].map(v => `
          <path d="M${x(0)} ${y(v)}H${x(10)}" stroke="var(--line)"/>
          <text x="${x(0)-7}" y="${y(v)+4}" text-anchor="end">$${v}M</text>`).join('')}
        ${ticks.map(t => `<text x="${x(t)}" y="${height-9}" text-anchor="middle">${t === 0 ? 'Start' : 'Year ' + t}</text>`).join('')}
        <polygon points="${band.join(' ')}" fill="var(--teal)" opacity=".16"/>
        <path d="M${x(0)} ${y(100)}H${x(10)}" stroke="var(--rust)" stroke-dasharray="6 4" stroke-width="1.7"/>
        <polyline points="${median.map(point).join(' ')}" stroke="var(--teal)" stroke-width="2.5" fill="none"/>
        <circle cx="${x(10)}" cy="${y(median[10])}" r="4.5" fill="var(--teal)"/>
      </svg>`;
  }

  function select(i) {
    selected = i;
    buttons.forEach((button, j) => button.setAttribute('aria-pressed', String(i === j)));
    const {reached, median, low, high} = scenarios[i];
    finding.textContent = `With $${median[0]}M at the start, ${(reached / 1000).toFixed(1)}% of paths finish at or above $100M. The year-ten median is $${median[10].toFixed(2)}M, with the middle 80% between $${low[10].toFixed(2)}M and $${high[10].toFixed(2)}M.`;
    draw();
  }

  lab.querySelector('#wealth-controls').hidden = false;
  buttons.forEach((button, i) => button.addEventListener('click', () => select(i)));
  select(selected);
  new ResizeObserver(draw).observe(plot);
})();
