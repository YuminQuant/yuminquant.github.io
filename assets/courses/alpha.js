(() => {
  const figure = document.querySelector('#alpha-study');
  if (!figure) return;

  // Selected out-of-sample models in Table 9 of the CFRM 521 group report.
  // Columns after the name are mean IC, ICIR, and fraction of dates with IC > 0.
  const models = {
    5: [
      ['LSTM', 0.0408, 0.45, 0.6936],
      ['LogSig + MLP', 0.0232, 0.40, 0.6758],
      ['15-minute GRU', 0.0458, 0.43, 0.6832],
      ['Joint GRU', 0.0438, 0.39, 0.6717],
      ['Two-stage GRU', 0.0449, 0.42, 0.6771],
    ],
    20: [
      ['OLS', 0.0496, 0.48, 0.7012],
      ['PCA + OLS', 0.0499, 0.47, 0.7002],
      ['Ridge', 0.0498, 0.46, 0.7006],
      ['Lasso', 0.0468, 0.43, 0.6949],
      ['Elastic net', 0.0469, 0.43, 0.6908],
      ['Random forest', 0.0499, 0.43, 0.6780],
      ['XGBoost', 0.0575, 0.47, 0.6918],
      ['MLP', 0.0537, 0.49, 0.7006],
    ],
  };
  const metrics = [
    { label: 'Mean IC', max: 0.06, ticks: ['0', '0.03', '0.06'], format: x => x.toFixed(4) },
    { label: 'ICIR', max: 0.5, ticks: ['0', '0.25', '0.50'], format: x => x.toFixed(2) },
    { label: 'Share of dates with positive IC', max: 1, ticks: ['0', '50%', '100%'], format: x => (x * 100).toFixed(2) + '%' },
  ];
  const finding = figure.querySelector('.finding');
  const notes = {
    5: [
      finding.textContent,
      'ICIR measures the mean IC relative to its variability over time. The LSTM on existing factors led this group at 0.45, despite a lower mean IC than all three GRUs.',
      'The LSTM had positive IC on 69.36% of dates. The 15-minute GRU had a higher mean IC but a slightly lower share of positive dates at 68.32%.',
    ],
    20: [
      'XGBoost averaged 0.0575. Among my linear models, principal component regression and ordinary least squares (OLS) differed by just 0.0003 in mean IC.',
      'ICIR measures the mean IC relative to its variability over time. The MLP led at 0.49, narrowly ahead of ordinary least squares at 0.48.',
      'Ordinary least squares had positive IC on 70.12% of dates. XGBoost had a higher mean IC, yet its share of positive dates was 69.18%.',
    ],
  };
  const rows = figure.querySelector('#alpha-rows');
  const scale = figure.querySelector('.alpha-scale');
  const buttons = figure.querySelectorAll('button');
  let horizon = 5;
  let metric = 0;

  function render() {
    const { label, max, ticks, format } = metrics[metric];
    const data = models[horizon];
    const highest = Math.max(...data.map(row => row[metric + 1]));
    rows.setAttribute('aria-label', label + ' for the ' + horizon + '-day target');
    rows.replaceChildren(...data.map(([name, ...scores]) => {
      const row = document.createElement('div');
      const title = document.createElement('dt');
      const value = document.createElement('dd');
      title.textContent = name;
      value.textContent = format(scores[metric]);
      row.classList.toggle('alpha-peak', scores[metric] === highest);
      row.style.setProperty('--alpha-width', scores[metric] / max * 100 + '%');
      row.append(title, value);
      return row;
    }));
    scale.replaceChildren(...ticks.map(tick => {
      const label = document.createElement('span');
      label.textContent = tick;
      return label;
    }));
    for (const button of buttons) {
      const active = Number(button.dataset.horizon) === horizon || Number(button.dataset.metric) === metric;
      button.setAttribute('aria-pressed', String(active));
    }
    finding.textContent = notes[horizon][metric];
  }

  for (const button of buttons) {
    button.addEventListener('click', () => {
      if (button.hasAttribute('data-horizon')) horizon = Number(button.dataset.horizon);
      else metric = Number(button.dataset.metric);
      render();
    });
  }
  render();
  figure.querySelector('#alpha-controls').hidden = false;
})();
