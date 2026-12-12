(() => {
  // Population moments from sections 17 and 28. All costs and payoffs are in bp.
  const candidates = Array.from({ length: 30 }, (_, index) => {
    const length = index + 1;
    let variance = length * 3.25;
    for (let k = 1; k < length; k++) variance += 2 * (length - k) * 0.9 ** k;
    return {
      length,
      gross: (1 - 0.9 ** length) / (0.1 * Math.sqrt(variance)),
      traded: 2 * Math.sqrt((3.25 - 0.9 ** length) / (Math.PI * variance))
    };
  });

  const slider = document.querySelector("#cost");
  const plot = document.querySelector(".cost-plot");
  const result = document.querySelector("#result");
  const value = document.querySelector("#cost-value");
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  plot.append(svg);

  function draw() {
    const cost = slider.valueAsNumber;
    const returns = candidates.map(({ gross, traded }) => gross - cost * traded);
    const peak = Math.max(...returns);
    const winner = returns.indexOf(peak);
    const { width, height } = svg.getBoundingClientRect();
    const step = (width - 48) / returns.length;
    const tick = Math.min(...returns) < -0.4 ? 0.5 : 0.2;
    const bottom = tick * Math.floor(Math.min(0, ...returns) / tick);
    const top = tick * Math.ceil(0.8 / tick);
    const y = n => 12 + (top - n) / (top - bottom) * (height - 42);
    let chart = "";
    for (let i = Math.round(bottom / tick); i <= Math.round(top / tick); i++) {
      const pos = y(i * tick);
      chart += `<text x="35" y="${pos + 4}" text-anchor="end">${(i * tick).toFixed(1)}</text>
        <path d="M40 ${pos} H${width - 8}" stroke="${i === 0 ? "#777080" : "#e6e2e8"}"/>`;
    }
    returns.forEach((net, i) => {
      const x = 40 + step * (i + 0.5);
      const color = i === winner ? "#006c67" : net < 0 ? "#b45e40" : "#9786af";
      chart += `<rect x="${x - step * 0.38}" y="${y(Math.max(0, net))}" width="${step * 0.76}" height="${Math.abs(y(net) - y(0))}" fill="${color}">
        <title>${i + 1} bars · ${net.toFixed(3)} bp</title></rect>`;
      if (i === 0 || (i + 1) % 5 === 0) {
        chart += `<text x="${x}" y="${height - 10}" text-anchor="middle">${i + 1}</text>`;
      }
    });
    svg.innerHTML = chart;
    value.value = cost.toFixed(2) + " bp";
    slider.setAttribute("aria-valuetext", value.value);
    result.innerHTML = `A <strong>${winner + 1}-bar lookback</strong> gives the highest net return, <strong>${peak.toFixed(3)} bp per bar</strong>.${winner === 4 ? "" : " The five-bar signal earns " + returns[4].toFixed(3) + " bp."}`;
  }

  document.getElementById("controls").hidden = false;
  slider.addEventListener("input", draw);
  window.addEventListener("resize", draw);
  draw();
})();
