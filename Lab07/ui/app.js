const $ = (id) => document.getElementById(id);
let options = null;

function addOptions(select, values, placeholder) {
  select.innerHTML = "";
  const first = document.createElement("option");
  first.value = ""; first.textContent = placeholder || "Select";
  select.appendChild(first);
  values.forEach(value => {
    const option = document.createElement("option");
    option.value = value; option.textContent = value;
    select.appendChild(option);
  });
}

async function loadOptions() {
  const response = await fetch("/options");
  if (!response.ok) throw new Error("Could not load the car options.");
  options = await response.json();
  addOptions($("brand"), options.brands, "Choose make");
  addOptions($("condition"), options.conditions, "Choose condition");
  addOptions($("fuel"), options.fuel_types, "Choose fuel");
  addOptions($("city"), options.registered_cities, "Choose city");
  addOptions($("transaction"), options.transaction_types, "Choose sale type");
  const years = [];
  for (let y = options.year_max; y >= options.year_min; y--) years.push(y);
  addOptions($("year"), years, "Choose year");
  updateModels();
}

function updateModels(selected = "") {
  const brand = $("brand").value;
  addOptions($("model"), brand ? options.models_by_brand[brand] : [], brand ? "Choose model" : "Choose a brand first");
  if (selected) $("model").value = selected;
}

$("brand").addEventListener("change", () => updateModels());
$("condition").addEventListener("change", () => {
  const isNew = $("condition").value.toLowerCase() === "new";
  $("km").disabled = isNew;
  $("km").value = isNew ? 0 : "";
  $("km-note").textContent = isNew ? "New cars are automatically set to 0 km." : "Enter the distance driven in kilometres.";
});

$("car-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = document.querySelector(".submit-btn");
  button.disabled = true;
  button.querySelector("span").textContent = "Calculating estimate…";
  const payload = {
    brand: $("brand").value, model: $("model").value,
    condition: $("condition").value, fuel: $("fuel").value,
    registered_city: $("city").value, transaction_type: $("transaction").value,
    year: Number($("year").value), km_driven: Number($("km").value || 0)
  };
  try {
    const response = await fetch("/predict", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Please check the details and try again.");
    showResult(data);
  } catch (error) {
    alert(error.message);
  } finally {
    button.disabled = false;
    button.querySelector("span").textContent = "Calculate estimated value";
  }
});

function money(value) {
  return `${Number(value || 0).toFixed(2)} lakh`;
}

function drawYearChart(points) {
  const svg = $("year-chart");
  const empty = $("chart-empty");
  if (!Array.isArray(points) || points.length < 2) {
    svg.innerHTML = "";
    empty.hidden = false;
    return;
  }
  empty.hidden = true;
  const width = 520, height = 190, left = 42, right = 16, top = 15, bottom = 34;
  const values = points.map(p => Number(p.price_lakh));
  const min = Math.min(...values), max = Math.max(...values);
  const span = Math.max(max - min, 1);
  const x = i => left + (i * (width - left - right)) / (points.length - 1);
  const y = v => top + ((max - v) / span) * (height - top - bottom);
  const coords = points.map((p, i) => [x(i), y(Number(p.price_lakh))]);
  const line = coords.map((p, i) => `${i ? "L" : "M"}${p[0]},${p[1]}`).join(" ");
  const area = `${line} L${coords[coords.length-1][0]},${height-bottom} L${coords[0][0]},${height-bottom} Z`;
  const grid = [0, 1, 2].map(i => {
    const gy = top + i * ((height - top - bottom) / 2);
    return `<line x1="${left}" y1="${gy}" x2="${width-right}" y2="${gy}" stroke="#e8edf5" stroke-dasharray="4 5"/>`;
  }).join("");
  const labels = points.map((p, i) => `<text x="${x(i)}" y="${height-10}" text-anchor="middle" fill="#8795aa" font-size="10">${p.year}</text>`).join("");
  const dots = coords.map((p, i) => `<circle cx="${p[0]}" cy="${p[1]}" r="4.5" fill="#fff" stroke="#3470dc" stroke-width="3"><title>${points[i].year}: ${money(points[i].price_lakh)}</title></circle>`).join("");
  svg.innerHTML = `${grid}<path d="${area}" fill="#3978f6" opacity=".10"/><path d="${line}" fill="none" stroke="#2864d7" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>${dots}${labels}`;
}

function showResult(data) {
  $("result-empty").hidden = true;
  $("result-content").hidden = false;
  $("result-name").textContent = `${data.year} ${data.brand} ${data.model}`;
  $("price-lakh").textContent = Number(data.estimate_lakh).toFixed(2);
  $("price-pkr").textContent = `Rs. ${Number(data.estimate_pkr).toLocaleString("en-PK")}`;
  $("range-low").textContent = money(data.lower_lakh);
  $("range-high").textContent = money(data.upper_lakh);
  $("market-range").textContent = `${Number(data.market_low_lakh ?? data.lower_lakh).toFixed(2)} – ${Number(data.market_high_lakh ?? data.upper_lakh).toFixed(2)} lakh`;
  $("typical-price").textContent = money(data.typical_asking_lakh ?? data.estimate_lakh);
  $("warning").textContent = data.warning;
  const spread = Math.max(Number(data.upper_lakh) - Number(data.lower_lakh), 0.01);
  const marker = Math.max(0, Math.min(100, ((Number(data.estimate_lakh) - Number(data.lower_lakh)) / spread) * 100));
  $("range-fill").style.width = "100%";
  $("range-marker").style.left = `${marker}%`;
  drawYearChart(data.year_chart);
  $("result-card").scrollIntoView({behavior:"smooth", block:"nearest"});
}

$("reset-btn").addEventListener("click", () => {
  $("result-content").hidden = true;
  $("result-empty").hidden = false;
  $("car-form").reset();
  $("km").disabled = false;
  updateModels();
});

loadOptions().catch(error => {
  $("brand").innerHTML = `<option value="">${error.message} Refresh the page.</option>`;
});
