(() => {
  const lab = document.querySelector('#transition');
  if (!lab) return;

  // Saved 65-REIT portfolios. Group totals use the displayed holdings in
  // hundredths of a percent, in the order exiting, retained, entering.
  const stages = [
    { future: 0,   totals: [2691, 7197, 111],  risk: 4.2609 },
    { future: 20,  totals: [2344, 6729, 926],  risk: 4.4654 },
    { future: 40,  totals: [1885, 6224, 1892], risk: 5.1654 },
    { future: 70,  totals: [1208, 5462, 3330], risk: 6.3597 },
    { future: 100, totals: [304, 4574, 5123],  risk: 3.1365 }
  ];
  const oldIndex = [26.55, 73.45, 0];
  const newIndex = [0, 45.30, 54.70];
  const groups = ['tr-out', 'tr-stay', 'tr-in'];
  const palette = ['var(--rust)', 'var(--accent)', 'var(--teal)'];
  const chart = lab.querySelector('.tr-stages');
  const rows = lab.querySelectorAll('tbody tr');
  const percent = value => value.toFixed(1) + '%';

  for (const stage of stages) {
    const sum = stage.totals.reduce((a, b) => a + b);
    stage.weights = stage.totals.map(value => 100 * value / sum);
    stage.benchmark = oldIndex.map((weight, i) =>
      (weight * (100 - stage.future) + newIndex[i] * stage.future) / 100
    );
  }

  function select(index) {
    const { weights, benchmark, future, risk } = stages[index];
    const when = ['Four weeks out', 'Three weeks out', 'Two weeks out', 'One week out', 'At the switch'][index];
    const detail = [
      'The benchmark is still the old index. The portfolio already holds ' + percent(weights[2]) + ' in additions.',
      'The new index contributes 20% of the benchmark. Continuing names still occupy ' + percent(weights[1]) + ' of the portfolio.',
      'The new index contributes 40% of the benchmark. Additions and deletions now have nearly equal portfolio weights.',
      'The new index contributes 70% of the benchmark, while the return hurdle still uses the old index. Estimated risk peaks here.',
      'The benchmark is entirely the new index. The portfolio still holds ' + percent(weights[0]) + ' in deleted names.'
    ][index];
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index)));
    lab.querySelector('[data-transition-stage]').textContent = future === 100 ? 'At the switch' : (4 - index) + ' wk out';
    rows.forEach((row, i) => {
      row.cells[1].textContent = percent(weights[i]);
      row.cells[2].textContent = percent(benchmark[i]);
    });
    lab.querySelector('.finding').textContent = when + ' · ' + detail + ' Estimated weekly tracking error is ' + risk.toFixed(2) + ' bp.';
  }

  // Thin translucent bands join successive target weights, never trade flows.
  const ns = 'http://www.w3.org/2000/svg';
  const ribbons = document.createElementNS(ns, 'svg');
  ribbons.setAttribute('viewBox', '0 0 100 100');
  ribbons.setAttribute('preserveAspectRatio', 'none');
  ribbons.setAttribute('aria-hidden', 'true');
  let upper = stages.map(() => 0);
  groups.forEach((group, i) => {
    const lower = stages.map((stage, j) => upper[j] + stage.weights[i]);
    const points = values => values.map((y, j) => (10 + j * 20) + ',' + y);
    const band = document.createElementNS(ns, 'polygon');
    band.setAttribute('points', [...points(upper), ...points(lower).reverse()].join(' '));
    band.setAttribute('fill', palette[i]);
    band.setAttribute('fill-opacity', '.16');
    ribbons.append(band);
    upper = lower;
  });
  chart.append(ribbons);

  const buttons = stages.map((stage, i) => {
    const button = document.createElement('button');
    button.type = 'button';
    const weeks = 4 - i;
    button.setAttribute('aria-label', weeks ? weeks + (weeks === 1 ? ' week' : ' weeks') + ' before the switch' : 'At the switch');
    const bar = document.createElement('span');
    bar.className = 'tr-bar';
    bar.setAttribute('aria-hidden', 'true');
    groups.forEach((group, j) => {
      const block = document.createElement('span');
      block.className = group;
      block.style.height = stage.weights[j] + '%';
      bar.append(block);
    });
    button.append(bar, weeks + ' wk');
    button.addEventListener('click', () => select(i));
    chart.append(button);
    return button;
  });
  select(4);
  lab.querySelector('[data-transition-chart]').hidden = false;
})();

(() => {
  const panel = document.getElementById('realized-study');
  if (!panel) return;
  // Notebook output for weeks ending 12 Dec 2025 through 9 Jan 2026.
  // Daily portfolio return less the index in force or the blended risk benchmark, in bp.
  const spreads = {
    current: [-2.143892, 1.822133, 0.041579, -3.109871, -0.416799],
    blend: [-2.143892, 0.222942, 1.064080, -0.272367, -0.416799]
  };
  const controls = panel.querySelector('.choices');
  const buttons = controls.querySelectorAll('button');
  const finding = panel.querySelector('.finding');
  const original = finding.textContent;
  function show(key) {
    for (const button of buttons) button.setAttribute('aria-pressed', String(key === button.dataset.benchmark));
    panel.querySelectorAll('dd').forEach((value, i) => {
      const n = spreads[key][i];
      value.textContent = (n < 0 ? '−' : '+') + Math.abs(n).toFixed(2);
      value.classList.toggle('loss', n < 0);
      value.style.setProperty('--width', Math.abs(n) / 3.25 * 50 + '%');
    });
    finding.textContent = key === 'current' ? original :
      'Against the blend, the average was −0.31 bp per day. The largest shortfall now comes in the first week, when the blend still matched the old index.';
  }
  for (const button of buttons) button.addEventListener('click', () => show(button.dataset.benchmark));
  controls.hidden = false;
  show('current');
})();
