(() => {
  const panel = document.querySelector('#blend');
  const find = selector => panel.querySelector(selector);
  const rho = find('#rho');
  const second = find('#second-ic');
  const presets = panel.querySelectorAll('.blend-presets button');
  const a = 0.05;

  function draw(r, perpendicular, angle) {
    // Coordinates in the orthonormal (X1, U) plane, with screen y reversed.
    const x = 126 * r;
    const y = -126 * perpendicular;
    find('#cone').setAttribute('d', `M0 0H126A126 126 0 0 0 ${x} ${y}Z`);
    find('#second-ray').setAttribute('x2', x);
    find('#second-ray').setAttribute('y2', y);
    find('#second-name').setAttribute('x', x + 7);
    find('#second-name').setAttribute('y', y - 2);
    find('#target-ray').setAttribute('x2', 84 * Math.cos(angle));
    find('#target-ray').setAttribute('y2', -84 * Math.sin(angle));
  }

  function update() {
    const r = Number(rho.value);
    const b = Number(second.value);
    const perpendicular = Math.sqrt(1 - r * r);
    const gap = b - r * a;
    // The zero-gain boundary falls exactly on slider ticks. Ignore round-off there.
    const delta = Math.abs(gap) < 1e-12 ? 0 : gap / perpendicular;
    const angle = Math.atan2(delta, a);
    const equal = (a + b) / Math.sqrt(2 + 2 * r);
    const signed = Math.hypot(a, delta);
    const ratio = delta * perpendicular / (a - r * b);
    find('#rho-value').value = r.toFixed(2);
    find('#second-value').value = b.toFixed(4);
    find('#equal-ic').textContent = equal.toFixed(5);
    find('#positive-ic').textContent = (delta > 0 ? signed : a).toFixed(5);
    find('#signed-ic').textContent = signed.toFixed(5);
    find('#blend-angle').textContent = (angle * 180 / Math.PI).toFixed(2) + '°';
    for (const button of presets) {
      const active = r === Number(button.dataset.rho) && b === Number(button.dataset.ic);
      button.setAttribute('aria-pressed', String(active));
    }
    draw(r, perpendicular, angle);

    let message;
    if (delta === 0) {
      message = 'The projected target lies on the first axis. The second score adds no linear predictive power. Keep the first score alone.';
    } else if (delta < 0) {
      message = `The target points below the first axis. Subtract ${(-ratio).toFixed(4)} units of X₂ from one unit of X₁ for the largest IC. With nonnegative weights, keep X₁ alone.`;
    } else {
      const share = 100 * ratio / (1 + ratio);
      const verdict = Math.abs(equal - a) < 1e-12 ? 'tie' : equal > a ? 'beat' : 'underperform';
      message = `The target lies inside the sector. Give X₂ ${share.toFixed(1)}% of the weight and the rest to X₁ for the largest IC. Equal weights ${verdict} the first factor.`;
    }
    if (delta !== 0 && signed.toFixed(5) === a.toFixed(5)) {
      message += ' The gain rounds to zero at five decimals.';
    }
    find('#blend-result').textContent = message;
  }

  for (const button of presets) {
    button.addEventListener('click', () => {
      rho.value = button.dataset.rho;
      second.value = button.dataset.ic;
      update();
    });
  }
  rho.addEventListener('input', update);
  second.addEventListener('input', update);
  update();
  find('#blend-controls').hidden = false;
})();
