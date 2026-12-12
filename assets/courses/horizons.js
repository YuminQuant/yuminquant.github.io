(() => {
  const lab = document.getElementById('planning');
  const byId = id => lab.querySelector('#' + id);
  const labels = lab.querySelectorAll('button[data-path]');
  const scenarios = { reverse: [16, -16, -46], slow: [1, 10, 55], pulse: [8, 8, 8] };
  let path = 'reverse';

  // Cumulative forecasts in basis points at 1, 5 and 20 days.
  function spreads([day, week, month]) {
    return [day, ...Array(4).fill((week - day) / 4), ...Array(15).fill((month - week) / 15)];
  }

  // Each state is an integer equity weight from 0 to 100. For a given day,
  // maximize V(j) - fee * |i-j| over the next weight j for every old weight i.
  // Left and right sweeps give the exact maximum on this grid in linear time.
  function trade(returns, start, horizon, fee, current) {
    const value = new Float64Array(101);
    const best = new Int16Array(101);
    const end = Math.min(returns.length, start + horizon);
    for (let d = end - 1; d >= start; d--) {
      for (let i = 0; i <= 100; i++) {
        const x = (i - 50) / 100;
        value[i] += returns[d] * x - 20 * x * x;
        best[i] = i;
      }
      function extend(i, neighbor) {
        const score = value[neighbor] - fee / 100;
        if (score > value[i] + 1e-10) {
          value[i] = score;
          best[i] = best[neighbor];
        }
      }
      for (let i = 1; i <= 100; i++) extend(i, i - 1);
      for (let i = 99; i >= 0; i--) extend(i, i + 1);
    }
    return best[current];
  }

  function simulate(returns, horizon, fee) {
    let previous = 50;
    let turnover = 0;
    let score = 0;
    const weights = returns.map((a, t) => {
      const weight = trade(returns, t, horizon, fee, previous);
      const x = (weight - 50) / 100;
      score += a * x - 20 * x * x;
      turnover += Math.abs(weight - previous);
      previous = weight;
      return weight;
    });
    const cost = fee * turnover / 100;
    return { weights, turnover, cost, objective: score - cost };
  }

  function draw(daily, planned) {
    const width = Math.max(226, byId('trajectory').clientWidth);
    const x = d => 42 + (width - 52) * d / 20;
    const y = w => 10 + (100 - w) * 1.95;
    const steps = weights => weights.map((w, i) =>
      'V' + y(w) + 'H' + x(i + 1)).join('');
    let svg = '<svg width="100%" height="238" aria-hidden="true">';
    for (const w of [0, 25, 50, 75, 100]) {
      svg += '<text x="34" text-anchor="end" y="' + (y(w) + 4) + '">' + w + '%</text>' +
        '<path stroke="' + (w === 50 ? '#adb6c0' : '#e1e4e7') + '" d="M42 ' + y(w) + 'H' + x(20) + '"/>';
    }
    for (const d of [1, 5, 10, 15, 20]) {
      svg += '<text text-anchor="middle" x="' + x(d - 0.5) + '" y="226">' + (d === 1 ? 'Day ' : '') + d + '</text>';
    }
    svg += '<g fill="none" stroke-linejoin="round"><path d="M42 ' + y(50) + steps(planned.weights) +
      '" stroke="var(--teal)" stroke-width="4"/><path d="M42 ' + y(50) + steps(daily.weights) +
      '" stroke="var(--rust)" stroke-dasharray="6 4" stroke-width="2.5"/></g></svg>';
    byId('trajectory').innerHTML = svg;
  }

  let daily, planned;
  function render() {
    const days = Number(byId('days').value);
    const cost = Number(byId('cost').value);
    const forecast = scenarios[path];
    const series = spreads(forecast);
    byId('days-out').value = days + (days === 1 ? ' day' : ' days');
    byId('cost-out').value = cost + ' bp';
    byId('outlook').textContent = 'Forecast equity lead over bonds, in bp · ' +
      forecast.map((bp, i) => ['1 day ', '5 days ', '20 days '][i] + (bp > 0 ? '+' : '') + bp).join('  /  ');
    for (const button of labels) button.setAttribute('aria-pressed', String(path === button.dataset.path));
    daily = simulate(series, 1, cost);
    planned = simulate(series, days, cost);
    draw(daily, planned);
    [daily, planned].forEach((run, column) => {
      const values = [run.weights[0] + '%', run.turnover + '%', run.cost.toFixed(2), run.objective.toFixed(2)];
      lab.querySelectorAll('tbody tr').forEach((row, i) => {
        row.querySelectorAll('td')[column].textContent = values[i];
      });
    });
    const diff = planned.turnover - daily.turnover;
    const equal = daily.weights.every((w, i) => w === planned.weights[i]);
    const reason = days === 1 ? 'Both rules now solve the same one-day problem.' :
      cost === 0 ? 'With free trading, neither strategy needs to anticipate the cost of reversing an order.' :
      'The extra days do not change the best first trade at any rebalance on this grid.';
    lab.querySelector('.finding').textContent = equal ? 'The paths coincide. ' + reason :
      'On day one the planner holds ' + planned.weights[0] + '% in equities versus ' + daily.weights[0] +
      '% for the one-day rule. ' + (diff === 0 ? 'Total turnover is the same.' :
      'The planner moves ' + Math.abs(diff) + '% of portfolio value ' + (diff < 0 ? 'less' : 'more') + ' over 20 days.');
  }
  for (const button of labels) button.addEventListener('click', () => { path = button.dataset.path; render(); });
  for (const id of ['days', 'cost']) byId(id).addEventListener('input', render);
  byId('planner').hidden = false;
  render();
  new ResizeObserver(() => draw(daily, planned)).observe(byId('trajectory'));
})();
