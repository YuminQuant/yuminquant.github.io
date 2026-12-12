(() => {
  const lab = document.getElementById('intraday');
  if (!lab) return;
  const buttons = [...lab.querySelectorAll('button')];
  const plot = lab.querySelector('.plot');
  const rows = lab.querySelectorAll('tbody tr');
  const finding = lab.querySelector('.finding');
  const clock = minute => {
    const time = 570 + minute;
    return [Math.floor(time / 60), time % 60].map(n => String(n).padStart(2, '0')).join(':');
  };

  // The close of bar i is the open of bar i+1. Bars 0–119 start at 09:30–11:29.
  function morning(reversal) {
    const times = [0, 13, 27, 45, 59, 74, 81, 88, 95, 101, 109, 119];
    const levels = [100, 99.80, 99.68, 99.22, 98.92, 98.73, 98.90, 99.35].concat(
      reversal ? [99.86, 100.35, 100.78, 101.02] : [99.05, 98.80, 98.58, 98.30]
    );
    let amount = 0, volume = 0, segment = 1;
    return Array.from({length: 120}, (_, i) => {
      if (i > times[segment]) segment++;
      const t = (i - times[segment - 1]) / (times[segment] - times[segment - 1]);
      const close = levels[segment - 1] * (1 - t) + levels[segment] * t;
      const size = i < 45 ? 1 : 3;
      amount += size * close;
      volume += size;
      const width = 0.2 + 0.3 * i / 119;
      return {close, vwap: amount / volume, lower: 100 - width, upper: 100 + width, minute: i + 1};
    });
  }

  let bars, entry, stop, original;
  function draw() {
    const width = Math.max(224, plot.clientWidth);
    const small = width < 440;
    const height = small ? 254 : 288;
    const x = minute => 34 + (width - 58) * minute / 120;
    const y = price => 31 + (height - 70) * (101.25 - price) / 3.25;
    const points = field => bars.map(b => x(b.minute) + ',' + y(b[field]));
    const area = points('upper').concat(points('lower').reverse()).join(' ');
    const ticks = small ? [0, 60, 120] : [0, 30, 60, 90, 120];
    const events = [
      [entry, 'Sell', 'var(--ink)'],
      [stop, 'Stop', 'var(--rust)'],
      [original || bars.at(-1), original ? 'Cover' : 'Mark', 'var(--teal)']
    ];
    plot.innerHTML = `
      <svg width="100%" height="${height}" viewBox="0 0 ${width} ${height}">
        ${[98, 99, 100, 101].map(v => `
          <path d="M34 ${y(v)}H${x(120)}" stroke="var(--line)"/>
          <text x="27" y="${y(v)+4}" text-anchor="end">${v}</text>`).join('')}
        ${ticks.map(t => `<text x="${x(t)}" y="${height-10}" text-anchor="middle">${clock(t)}</text>`).join('')}
        <polygon points="${area}" fill="#c9e3df" opacity=".78"/>
        <polyline points="${points('vwap').join(' ')}" stroke="var(--rust)" stroke-width="1.8" stroke-dasharray="5 3" fill="none"/>
        <polyline points="${points('close').join(' ')}" stroke="var(--ink)" stroke-width="2.4" fill="none"/>
        ${events.map(([b, label, color]) => `
          <path d="M${x(b.minute)} 21V${y(b.close)}" stroke="${color}" stroke-opacity=".55" stroke-dasharray="3 3"/>
          <circle cx="${x(b.minute)}" cy="${y(b.close)}" r="4.5" fill="${color}" stroke="white" stroke-width="1.2"/>
          <text x="${x(b.minute) + (width < 300 && b === original ? 10 : 0)}" y="14" text-anchor="middle" fill="${color}">${label}</text>`).join('')}
      </svg>`;
  }

  function render(index) {
    buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(index === i)));
    bars = morning(index === 0);
    entry = bars[59]; // One short trade from the 10:29 close signal.
    const after = bars.slice(60);
    stop = after.find(b => b.close > Math.min(b.lower, b.vwap));
    original = after.find(b => b.close > b.upper);
    const labels = ['Tighter exit', original ? 'Original exit' : 'Still open'];
    [stop, original || bars.at(-1)].forEach((bar, i) => {
      const move = 100 * (entry.close - bar.close) / entry.close;
      const cells = rows[i].cells;
      cells[0].innerHTML = labels[i] + ' <span>' + clock(bar.minute) + '</span>';
      cells[1].textContent = bar.close.toFixed(3);
      cells[2].textContent = (move < 0 ? '−' : '+') + Math.abs(move).toFixed(2) + '%';
    });
    finding.textContent = 'Both rules sell at 10:30. The tighter rule covers at ' + clock(stop.minute) +
      ' when the rebound crosses VWAP. ' + (original ?
        'Waiting for the opposite band keeps the short open until ' + clock(original.minute) + ', deepening the loss.' :
        'The original short is still open at 11:30. Its gain at that point is unrealized.');
    draw();
  }
  lab.querySelector('#intraday-controls').hidden = false;
  buttons.forEach((b, i) => b.addEventListener('click', () => render(i)));
  render(0);
  new ResizeObserver(draw).observe(plot);
})();
