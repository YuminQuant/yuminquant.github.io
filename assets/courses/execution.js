(() => {
  const lab = document.querySelector('#execution');
  if (!lab) return;
  const buttons = lab.querySelectorAll('[data-exec-view]');
  const range = lab.querySelector('input');
  const plot = lab.querySelector('.plot');
  const output = lab.querySelector('output');
  const finding = lab.querySelector('.finding');
  const left = 55;
  const right = 15;

  // Jan 4, 2023. Fractions of the order in each 24-decision block, in percent.
  // Actor–critic finished in the first block. The last block sells the remainder.
  const blocks = [0, 0, 20, 28, 16, 8, 0, 0, 16, 12];
  const dqn = [0];
  for (const size of blocks) dqn.push(dqn[dqn.length - 1] + size);
  const actor = dqn.map((_, i) => i ? 100 : 0);
  const twap = dqn.map((_, i) => 10 * i);
  let view = 'sold';

  function describe(gap) {
    if (!gap) return 'on schedule';
    const units = Math.abs(gap) === 1 ? ' point ' : ' points ';
    return Math.abs(gap) + units + (gap < 0 ? 'behind' : 'ahead');
  }

  function render() {
    const i = range.valueAsNumber;
    const gap = view === 'gap';
    buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.execView === view)));
    output.value = i + ' of 10';
    finding.textContent = gap
      ? 'At checkpoint ' + i + ', the actor–critic was ' + describe(actor[i] - twap[i]) +
          ' and the DQN was ' + describe(dqn[i] - twap[i]) + ' relative to TWAP. Gaps are in percentage points.'
      : 'At checkpoint ' + i + ', the actor–critic had sold ' + actor[i] + '% of the order, the DQN ' +
          dqn[i] + '% and TWAP ' + twap[i] + '%. The DQN sold ' + blocks[i - 1] + '% of the original order in this block.';

    const width = plot.clientWidth;
    const height = width < 400 ? 230 : 280;
    const x = step => left + (width - left - right) * step / 10;
    const y = value => 16 + (height - 49) * (100 - value) / (gap ? 125 : 100);
    function curve(series, color, dashed = false) {
      const values = series.map((v, k) => v - (gap ? twap[k] : 0));
      const coords = values.map((v, k) => x(k) + ',' + y(v)).join(' ');
      const stroke = 'var(--' + color + ')';
      return '<polyline points="' + coords + '" fill="none" stroke="' + stroke +
        '" stroke-linejoin="round" ' + (dashed ? 'stroke-width="2" stroke-dasharray="5 4"' : 'stroke-width="2.5"') + '/>' +
        values.map((v, k) => '<circle cx="' + x(k) + '" cy="' + y(v) +
          '" fill="' + stroke + '" r="' + (k === i ? 5.5 : 2.5) + '"' +
          (k === i ? ' stroke="white" stroke-width="1.5"' : '') + '/>').join('');
    }
    let markup = '<svg width="100%" height="' + height + '">';
    for (let tick = gap ? -25 : 0; tick <= 100; tick += 25) {
      markup += '<path stroke="var(--line)" d="M' + left + ' ' + y(tick) + 'H' + x(10) + '"/>' +
        '<text x="' + (left - 7) + '" y="' + (y(tick) + 4) + '" text-anchor="end">' +
        tick + (gap ? ' pp' : '%') + '</text>';
    }
    for (let step = 0; step <= 10; step++) {
      markup += '<text x="' + x(step) + '" y="' + (height - 9) + '" text-anchor="middle"' +
        (step === i ? ' font-weight="bold" fill="var(--ink)"' : '') + '>' + step + '</text>';
    }
    markup += '<path d="M' + x(i) + ' 8V' + (height - 28) + '" stroke="var(--accent)" stroke-dasharray="2 3"/>';
    plot.innerHTML = markup + curve(twap, 'muted', true) + curve(actor, 'rust') + curve(dqn, 'teal') + '</svg>';
  }

  lab.querySelector('#execution-controls').hidden = false;
  for (const button of buttons) button.addEventListener('click', () => {
    view = button.dataset.execView;
    render();
  });
  plot.addEventListener('click', event => {
    const pos = event.clientX - plot.getBoundingClientRect().left - left;
    range.value = Math.round(10 * pos / (plot.clientWidth - left - right));
    render();
  });
  range.addEventListener('input', render);
  render();
  new ResizeObserver(render).observe(plot);
})();
