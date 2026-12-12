(() => {
  const steps = 64;

  // Xorshift32 and a polar transform. Reuse each pair of independent normals.
  function normalStream() {
    let state = 12345, spare;
    function uniform() {
      state ^= state << 13;
      state ^= state >>> 17;
      state ^= state << 5;
      return (state >>> 0) / 2147483648 - 1;
    }
    return () => {
      if (spare !== undefined) {
        const value = spare;
        spare = undefined;
        return value;
      }
      let a, b, r;
      do {
        a = uniform();
        b = uniform();
        r = a * a + b * b;
      } while (r >= 1 || r === 0);
      const scale = Math.sqrt(-2 * Math.log(r) / r);
      spare = b * scale;
      return a * scale;
    };
  }

  function cdf(x) {
    if (Math.abs(x) > 8) return x > 0 ? 1 : 0;
    let sum = x, term = x;
    for (let k = 3; k < 251; k += 2) {
      term *= x * x / k;
      sum += term;
      if (Math.abs(term) < 1e-16) break;
    }
    return Math.max(0, Math.min(1, .5 + sum * Math.exp(-.5 * x * x) / Math.sqrt(2 * Math.PI)));
  }

  // Both the terminal spot and the equally weighted geometric mean are lognormal.
  function reference({ contract, term, rate, vol, spot, strike }) {
    if (contract !== "call" && contract !== "asian") return null;
    const asian = contract === "asian";
    const sign = asian ? -1 : 1;
    const mean = Math.log(spot) + (rate - vol * vol / 2) * term * (asian ? .5 : 1);
    const variance = vol * vol * term * (asian ? (2 * steps + 1) / (6 * (steps + 1)) : 1);
    const sd = Math.sqrt(variance);
    const d2 = (mean - Math.log(strike)) / sd;
    const expected = Math.exp(mean + variance / 2) * cdf(sign * (d2 + sd)) - strike * cdf(sign * d2);
    return Math.max(0, sign * Math.exp(-rate * term) * expected);
  }

  function simulate(settings) {
    const { contract, spot, strike, term, rate, vol, count, barrier } = settings;
    const normal = normalStream();
    const dt = term / steps, drift = (rate - vol * vol / 2) * dt, sd = vol * Math.sqrt(dt);
    const discount = Math.exp(-rate * term), start = Math.log(spot);
    const sample = [], estimates = [];
    let mean = 0, m2 = 0, hits = 0;
    for (let i = 1; i <= count; i++) {
      let logPrice = start, sum = start, maximum = start;
      const path = i <= 6 ? [spot] : null;
      for (let j = 0; j < steps; j++) {
        logPrice += drift + sd * normal();
        maximum = Math.max(maximum, logPrice);
        sum += logPrice;
        if (path) path.push(Math.exp(logPrice));
      }
      if (path) sample.push(path);
      const hit = barrier !== null && maximum >= Math.log(barrier);
      if (hit) hits++;
      let payoff = Math.max(Math.exp(logPrice) - strike, 0);
      if (contract === "asian") payoff = Math.max(strike - Math.exp(sum / (steps + 1)), 0);
      if ((contract === "in" && !hit) || (contract === "out" && hit)) payoff = 0;
      const value = discount * payoff, delta = value - mean;
      mean += delta / i;
      m2 += delta * (value - mean);
      if (i % (count / 40) === 0) estimates.push([i, mean, Math.sqrt(m2 / (i * (i - 1)))]);
    }
    return { settings, sample, estimates, analytic: reference(settings), hitRate: hits / count };
  }

  const demo = document.querySelector(".mc-demo");
  if (!demo) return;
  const form = demo.querySelector("form"), fields = form.elements;
  const output = demo.querySelector(".demo-output");
  const svg = demo.querySelector("svg"), caption = demo.querySelector("figcaption");
  const metrics = demo.querySelectorAll("dd"), status = demo.querySelector(".demo-status");
  const switches = demo.querySelectorAll(".demo-switch button");
  let current, convergence = false;

  function readSettings() {
    const contract = fields.contract.value;
    const usesBarrier = contract === "in" || contract === "out";
    fields.barrier.parentElement.hidden = fields.barrier.disabled = !usesBarrier;
    return {
      contract, spot: +fields.spot.value, strike: +fields.strike.value,
      rate: fields.rate.value / 100, vol: fields.vol.value / 100, term: +fields.term.value,
      count: +fields.count.value, barrier: usesBarrier ? +fields.barrier.value : null
    };
  }

  function draw() {
    const { settings, estimates, sample, analytic } = current;
    const { contract, strike, barrier, count, term } = settings;
    const width = svg.clientWidth, height = svg.clientHeight;
    if (!width || !height) return;
    const gold = "#996119", purple = "#593c84";
    const left = 57, right = width - 12, top = 15, bottom = height - 29;
    const x = t => left + t * (right - left);
    const asian = contract === "asian";
    const average = Math.exp(sample[0].reduce((sum, s) => sum + Math.log(s), 0) / sample[0].length);
    const guide = convergence ? analytic : barrier ?? (asian ? average : strike);
    const limits = convergence
      ? estimates.flatMap(([, m, s]) => [m - 1.96 * s, m + 1.96 * s])
      : sample.flat();
    if (guide !== null) limits.push(guide);
    const low = Math.min(...limits), high = Math.max(...limits);
    const pad = Math.max(.01, (high - low) * .07);
    const span = high - low + 2 * pad;
    const lower = low - pad;
    const y = p => bottom - (p - lower) / span * (bottom - top);
    const point = (t, p) => x(t).toFixed(2) + "," + y(p).toFixed(2);
    const label = (px, py, anchor, value) =>
      '<text x="' + px + '" y="' + py + '" text-anchor="' + anchor + '">' + value + '</text>';
    const line = (p, color, dash = "") =>
      '<path d="M' + point(0, p) + 'H' + right + '" stroke="' + color + '" stroke-dasharray="' + dash + '"/>';
    const curve = (points, attrs) => '<path d="M' + points.join("L") + '" ' + attrs + '/>';
    const grid = [];
    const power = Math.floor(Math.log10(span / 4));
    const unit = 10 ** power;
    const spacing = Math.round(span / (4 * unit)) * unit;
    const precision = Math.max(0, -power);
    for (let i = Math.ceil(lower / spacing); i * spacing <= lower + span; i++) {
      const p = i * spacing;
      grid.push(line(p, "#e4dfe7"), label(left - 8, y(p) + 4, "end", p.toFixed(precision)));
    }
    const start = estimates[0][0];
    const fraction = n => (n - start) / (count - start);
    const ticks = width < 390 ? [0, .5, 1] : [0, .25, .5, .75, 1];
    for (const t of ticks) {
      const n = t * count || start;
      const text = convergence ? n.toLocaleString("en-US") : +(t * term).toPrecision(3);
      const anchor = t === 1 ? "end" : t === 0 ? "start" : "middle";
      grid.push(label(x(convergence ? fraction(n) : t), height - 5, anchor, text));
    }
    if (convergence) {
      const series = k => estimates.map(([n, m, s]) => point(fraction(n), m + k * s));
      grid.push(curve(series(1.96).concat(series(-1.96).reverse()), 'fill="#e0d7ee" fill-opacity=".8"'));
      grid.push(curve(series(0), 'stroke="' + purple + '" stroke-width="2" fill="none"'));
      caption.textContent = "Running price by path count. Shading shows pointwise 95% normal intervals (\u00b11.96 SE)." +
        (analytic === null ? "" : " The dashed line marks the analytic price.");
    } else {
      for (let i = sample.length - 1; i >= 0; i--) {
        const points = sample[i].map((p, j) => point(j / steps, p));
        grid.push(curve(points, i === 0 ? 'stroke="' + purple + '" stroke-width="2" fill="none"' :
          'stroke="#8372a1" stroke-width="1.25" stroke-opacity=".58" fill="none"'));
      }
      caption.textContent = "Spot price over time in years for the first six paths. " + (barrier !== null
        ? "Dots mark the first observed hit of the dashed barrier."
        : asian ? "The dashed line marks the geometric mean of the dark path (" + average.toFixed(2) + ")."
          : "The dashed line marks the strike.");
    }
    if (guide !== null) grid.push(line(guide, gold, "6 4"));
    if (!convergence && barrier !== null) {
      for (const path of sample) {
        const j = path.findIndex(p => p >= barrier);
        if (j >= 0) grid.push('<circle cx="' + x(j / steps) + '" cy="' + y(path[j]) + '" r="4" stroke="white" fill="' + gold + '"/>');
      }
    }
    svg.setAttribute("aria-label", caption.textContent);
    svg.innerHTML = grid.join("");
  }

  function updateStatus() {
    const inputs = readSettings();
    const changed = Object.keys(inputs).some(key => current.settings[key] !== inputs[key]) || !form.checkValidity();
    const noPayoffs = current.estimates.at(-1)[1] === 0;
    output.classList.toggle("is-stale", changed);
    status.textContent = changed ? "Inputs changed. Run the simulation to update these results." :
      noPayoffs ? "No positive payoffs observed. Zero sample error can miss rare events." : "";
  }

  function show(result) {
    current = result;
    const [, price, se] = result.estimates.at(-1);
    metrics[0].textContent = price.toFixed(4);
    metrics[1].textContent = se.toFixed(4);
    metrics[2].previousElementSibling.textContent = result.analytic === null ? "Hit rate" : "Analytic price";
    metrics[2].textContent = result.analytic === null ? (100 * result.hitRate).toFixed(2) + "%" : result.analytic.toFixed(4);
    updateStatus();
    draw();
  }

  function selectChart(index) {
    convergence = index === 1;
    switches.forEach((button, i) => button.setAttribute("aria-pressed", String(i === index)));
    draw();
  }
  switches.forEach((button, i) => button.addEventListener("click", () => selectChart(i)));
  form.addEventListener("input", updateStatus);
  form.addEventListener("submit", event => {
    event.preventDefault();
    show(simulate(readSettings()));
    if (!status.textContent) status.textContent = "Simulation complete. " + current.settings.count.toLocaleString("en-US") + " paths generated.";
  });
  form.addEventListener("reset", () => setTimeout(() => {
    show(preview);
    selectChart(0);
  }));
  // Precomputed by simulate() for the initial settings. Only a form submission runs the sampler.
  const preview = {"settings":{"contract":"call","spot":100,"strike":100,"rate":0.05,"vol":0.2,"term":1,"count":10000,"barrier":null},"sample":[[100,103.4909889,102.221497,107.6218277,106.1074387,104.4954741,105.8644383,114.0956505,115.7893916,118.915633,115.3670061,114.6080104,115.307235,113.4309997,114.1879319,111.0516937,105.6633083,109.2658345,112.0373082,108.4652664,108.9430687,110.0121215,108.3976358,108.40203,110.5747361,111.2261227,103.9629218,100.4028827,104.4848639,104.9833797,103.1313696,98.2943169,97.6509878,93.4137811,94.3611521,95.3960706,95.7271856,92.1458228,94.628176,95.1364762,93.5744394,92.7578219,93.275759,94.7852707,95.4662466,92.7520479,93.0230619,92.5549253,87.9922999,88.2990932,87.0921229,87.4498765,91.1269416,89.5427423,88.432016,94.3392301,92.851056,95.1459786,100.5322796,98.8591046,97.5256812,99.4759069,103.8985804,105.9411411,102.3966583],[100,94.4225298,95.4740696,94.4999602,96.9873827,95.0797698,94.7372338,95.2390775,94.5641403,94.70179,94.1290123,95.20063,93.2893025,93.9627374,95.8888855,95.6063361,95.3003277,94.7047043,95.8510176,90.866439,94.2407017,96.0440355,94.1342889,92.0149598,93.7857459,96.2550987,96.6840837,97.046736,97.0723889,99.1776968,94.8681109,95.3446213,97.3168226,97.6490528,100.1728714,102.0899827,99.1677776,100.6794681,103.2441961,99.6852702,104.0533628,102.0595986,100.8942245,100.0893676,101.442089,98.3154493,100.3667937,104.2715181,99.9232333,98.7229494,97.8404446,99.8092367,97.5852017,96.6791135,95.4234352,97.2132469,94.5470029,96.0573499,96.6633808,98.9451003,98.9588059,102.1292722,105.9391431,108.5243598,108.0301402],[100,99.1872286,101.945443,100.9774849,96.2117915,96.3774522,93.893002,93.5434779,93.8321742,96.5791099,92.9083497,93.739864,93.767421,94.9865591,97.675164,101.5059462,103.1920023,102.1149111,102.4859178,101.6182422,101.1517946,101.3147216,105.3100652,111.3960152,113.6447504,115.3893735,112.8683857,116.8081581,118.2144487,111.9202123,116.0784708,114.3669217,118.5082195,121.0474636,118.3037632,120.3468117,116.845518,113.9875943,116.0366844,117.3405033,117.018087,116.6370349,116.769781,117.4046634,117.2560493,119.5517229,114.5027725,111.1350935,112.4661093,112.4093912,114.3562409,121.3622681,116.2923719,115.5080592,113.0383291,111.7216175,108.6769602,108.7970262,111.2279422,110.7861098,112.0527906,112.5145571,114.2510271,114.1605268,114.4564269],[100,103.4493277,106.8008055,106.2021002,105.4342202,103.6151136,100.6763866,99.3655941,100.6178657,100.0039415,101.8242344,99.2901648,100.2076958,98.7579099,98.3154005,99.3959012,98.6748493,99.967601,98.0105581,103.3557882,97.5119624,99.0751192,99.9198929,97.129837,93.9338944,94.0575514,92.5352715,87.5977441,85.9594208,86.3735283,86.4693477,86.9883142,87.1503123,85.0655912,84.6591342,86.161216,87.4352532,86.8292818,85.4867789,86.9452008,89.9951943,92.1800679,93.0263821,96.3086024,100.202571,102.6405073,99.47005,100.9851823,97.0535195,98.8139869,98.6478791,98.3376421,97.8254575,98.5141245,98.8425699,96.2969611,99.1871629,98.6660711,96.8186888,99.517635,92.626733,94.0978679,92.3825369,90.3837335,89.2596906],[100,102.5309016,101.9096721,100.8109363,103.0028752,106.7504533,110.8544638,112.7433655,112.9410292,114.2848558,117.4029443,114.4065939,113.0854685,115.6749626,120.2929073,119.1595913,119.3907448,119.3758928,116.9254868,119.4866556,115.6908451,116.720581,117.7049827,121.6515564,121.8958713,115.6541267,118.8872552,116.5946213,118.3557547,122.4692495,120.9326882,118.3290962,114.7981771,116.8216177,119.5200018,121.2043714,120.803579,118.471628,121.1429315,121.347702,115.4590398,116.7004952,121.0523336,120.3465683,128.5899444,132.6809642,131.5413673,129.5634307,130.4462431,134.1931027,135.109855,133.5240349,131.1955249,130.4407275,133.9752659,131.7925141,131.5351647,135.6210723,134.2443547,132.6113566,134.3559127,137.6743091,141.629873,145.863555,147.8247747],[100,94.6336619,94.2450178,94.0228928,92.591664,93.8636348,93.7759705,93.8167882,88.8089019,87.9630226,93.1577723,93.3800363,92.5081006,92.3047598,91.89019,92.7906448,92.646243,90.0000121,92.1531059,93.5313303,92.38673,95.9460241,101.7811953,100.0291607,101.1266736,101.0837615,101.8817973,100.7505601,97.988979,96.0424114,92.8856409,92.0612576,92.5916512,92.7491749,94.1950753,91.536548,89.2811543,93.5809802,98.4598409,97.8961744,95.8545451,97.2723822,95.9845358,96.611462,98.9972571,99.5694058,100.5291717,96.4467234,98.4160438,98.4624931,95.8394153,95.3239527,98.8998866,98.4003105,100.7141075,100.4520555,100.3784274,99.0516678,96.0579279,94.4938158,93.5625684,99.8157108,95.0697678,94.4602522,94.2427137]],"estimates":[[250,10.2111918,0.8803916],[500,9.6568814,0.6155731],[750,10.1709956,0.5208242],[1000,10.5251655,0.4557991],[1250,10.2901819,0.4049041],[1500,10.4235962,0.3753538],[1750,10.3594863,0.3445369],[2000,10.4262787,0.3275847],[2250,10.2547671,0.3067375],[2500,10.1987777,0.2930043],[2750,10.2335832,0.280053],[3000,10.1684928,0.2694835],[3250,10.3405974,0.2613069],[3500,10.2499376,0.2487429],[3750,10.2401865,0.2397518],[4000,10.2209047,0.2308968],[4250,10.2144675,0.2238087],[4500,10.1535224,0.2171008],[4750,10.1906307,0.2110128],[5000,10.2020246,0.2068855],[5250,10.2405813,0.2023587],[5500,10.2275471,0.1972642],[5750,10.2154722,0.1926289],[6000,10.2431633,0.188473],[6250,10.2106562,0.1845311],[6500,10.1906012,0.1814669],[6750,10.1604574,0.1780278],[7000,10.2281655,0.1755305],[7250,10.2857292,0.1731264],[7500,10.2759931,0.1702641],[7750,10.3575307,0.1678628],[8000,10.3657389,0.1651156],[8250,10.3407241,0.1622127],[8500,10.2754851,0.1591038],[8750,10.2504766,0.1567397],[9000,10.2491708,0.1543333],[9250,10.2229491,0.1521193],[9500,10.2578068,0.1503502],[9750,10.2913359,0.1485226],[10000,10.2970554,0.1466395]],"analytic":10.4505836,"hitRate":0};
  demo.hidden = false;
  show(preview);
  if ("ResizeObserver" in window) new ResizeObserver(draw).observe(svg);
  else window.addEventListener("resize", draw);
})();
