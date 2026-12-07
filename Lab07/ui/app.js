const $ = (id) => document.getElementById(id);
let options = null;
let allCars = [];
let visibleCount = 16;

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
function photoUrl(brand, model, width=700) {
  // Query-based real-world vehicle imagery; photos are illustrative, not trim verification.
  const q = encodeURIComponent(`${brand} ${model} car`);
  return `https://loremflickr.com/${width}/420/${q},car`;
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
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
  for (let y=options.year_max; y>=options.year_min; y--) years.push(y);
  addOptions($("year"), years, "Choose year");
  addOptions($("filter-brand"), options.brands, "All makes");
  updateModels();
  allCars = options.brands.flatMap(brand => options.models_by_brand[brand].map(model => ({brand, model})));
  renderGallery();
}
function updateModels(selected="") {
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
  button.disabled = true; button.querySelector("span").textContent = "Calculating estimate…";
  const payload = {
    brand: $("brand").value, model: $("model").value,
    condition: $("condition").value, fuel: $("fuel").value,
    registered_city: $("city").value, transaction_type: $("transaction").value,
    year: Number($("year").value), km_driven: Number($("km").value || 0)
  };
  try {
    const response = await fetch("/predict", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Please check the details and try again.");
    showResult(data);
  } catch (error) {
    alert(error.message);
  } finally {
    button.disabled = false; button.querySelector("span").textContent = "Estimate car value";
  }
});
function showResult(data) {
  $("result-empty").hidden = true;
  $("result-content").hidden = false;
  $("result-name").textContent = `${data.year} ${data.brand} ${data.model}`;
  $("price-lakh").textContent = data.estimate_lakh.toFixed(2);
  $("price-pkr").textContent = `Rs. ${data.estimate_pkr.toLocaleString("en-PK")}`;
  $("range-low").textContent = `${data.lower_lakh.toFixed(2)} lakh`;
  $("range-high").textContent = `${data.upper_lakh.toFixed(2)} lakh`;
  $("warning").textContent = data.warning;
  $("result-image").src = photoUrl(data.brand, data.model, 900);
  $("result-card").scrollIntoView({behavior:"smooth",block:"center"});
}
$("reset-btn").addEventListener("click", () => {
  $("result-content").hidden = true; $("result-empty").hidden = false;
  $("car-form").reset(); $("km").disabled = false; updateModels();
});
function renderGallery() {
  const search = $("search-cars").value.trim().toLowerCase();
  const brandFilter = $("filter-brand").value;
  const filtered = allCars.filter(car =>
    (!brandFilter || car.brand === brandFilter) &&
    (`${car.brand} ${car.model}`.toLowerCase().includes(search))
  );
  $("gallery-count").textContent = `${filtered.length.toLocaleString()} vehicles`;
  const shown = filtered.slice(0, visibleCount);
  $("car-gallery").innerHTML = shown.map(car => `
    <article class="car-card" data-brand="${escapeHtml(car.brand)}" data-model="${escapeHtml(car.model)}" tabindex="0" role="button" aria-label="Estimate ${escapeHtml(car.brand)} ${escapeHtml(car.model)}">
      <img loading="lazy" src="${photoUrl(car.brand,car.model,600)}" alt="${escapeHtml(car.brand)} ${escapeHtml(car.model)} car photo" onerror="this.src='/ui/assets/car-placeholder.svg'">
      <div class="car-card-body"><small>${escapeHtml(car.brand.toUpperCase())}</small><h3>${escapeHtml(car.model)}</h3><span>Estimate this car ↗</span></div>
    </article>`).join("") || '<div class="loading">No matching cars found.</div>';
  $("load-more").hidden = shown.length >= filtered.length;
}
$("car-gallery").addEventListener("click", (event) => {
  const card = event.target.closest(".car-card"); if (!card) return;
  $("brand").value = card.dataset.brand; updateModels(card.dataset.model);
  $("condition").value = options.conditions.includes("Used") ? "Used" : options.conditions[0];
  $("condition").dispatchEvent(new Event("change"));
  $("estimate").scrollIntoView({behavior:"smooth"});
});
$("car-gallery").addEventListener("keydown", event => {
  if (event.key === "Enter" || event.key === " ") { event.preventDefault(); event.target.closest(".car-card")?.click(); }
});
$("search-cars").addEventListener("input", () => {visibleCount=16;renderGallery();});
$("filter-brand").addEventListener("change", () => {visibleCount=16;renderGallery();});
$("load-more").addEventListener("click", () => {visibleCount+=16;renderGallery();});
loadOptions().catch(error => {
  $("car-gallery").innerHTML = `<div class="loading">${escapeHtml(error.message)} Please start the API service and refresh.</div>`;
});
