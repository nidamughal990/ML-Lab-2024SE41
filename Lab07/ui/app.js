const brandSelect = document.getElementById('brand');
const modelSelect = document.getElementById('model');
const fuelSelect = document.getElementById('fuel');
const yearSelect = document.getElementById('year');
const form = document.getElementById('prediction-form');
const statusText = document.getElementById('status');
const button = document.getElementById('submit-button');
const emptyResult = document.getElementById('result-empty');
const resultContent = document.getElementById('result-content');
let catalogue = null;

function fillSelect(select, values, placeholder) {
  select.innerHTML = '';
  select.add(new Option(placeholder, ''));
  values.forEach(value => select.add(new Option(value, value)));
}

async function loadOptions() {
  try {
    const [optionsResponse, statsResponse] = await Promise.all([fetch('/options'), fetch('/stats')]);
    if (!optionsResponse.ok) throw new Error('Car options could not be loaded. Refresh the page and try again.');
    catalogue = await optionsResponse.json();
    const stats = statsResponse.ok ? await statsResponse.json() : null;
    fillSelect(brandSelect, catalogue.brands, 'Select a brand');
    fillSelect(fuelSelect, catalogue.fuel_types, 'Select fuel type');
    const [minYear, maxYear] = catalogue.year_range;
    fillSelect(yearSelect, Array.from({length: maxYear-minYear+1}, (_,i) => String(maxYear-i)), 'Select year');
    yearSelect.value = '2015';
    if (stats) {
      document.getElementById('stat-brands').textContent = stats.brands;
      document.getElementById('stat-models').textContent = stats.models + '+';
      document.getElementById('stat-records').textContent = (stats.records/1000).toFixed(1) + 'K';
    }
  } catch (error) { statusText.textContent = error.message; }
}

brandSelect.addEventListener('change', () => {
  const models = catalogue?.brand_models?.[brandSelect.value] || [];
  fillSelect(modelSelect, models, models.length ? 'Select a model / variant' : 'Choose a brand first');
  modelSelect.disabled = !models.length;
  statusText.textContent = models.length ? `${models.length} model options available for ${brandSelect.value}.` : '';
});

form.addEventListener('submit', async event => {
  event.preventDefault();
  statusText.textContent = '';
  emptyResult.classList.remove('hidden');
  resultContent.classList.add('hidden');
  button.disabled = true;
  button.querySelector('span').textContent = 'Calculating estimate…';
  const payload = {
    brand: brandSelect.value,
    model: modelSelect.value,
    condition: document.querySelector('input[name="condition"]:checked').value,
    fuel: fuelSelect.value,
    year: Number(yearSelect.value),
    kilometers: Number(document.getElementById('kilometers').value)
  };
  try {
    const response = await fetch('/predict', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Prediction failed. Please check your details.');
    document.getElementById('price-lakh').textContent = `PKR ${data.predicted_price_lakh.toFixed(2)} lakh`;
    document.getElementById('price-pkr').textContent = `Approximately PKR ${data.predicted_price_pkr.toLocaleString('en-PK')}`;
    document.getElementById('selected-car').textContent = `${payload.brand} ${payload.model}`;
    document.getElementById('selected-condition').textContent = payload.condition;
    document.getElementById('selected-fuel').textContent = payload.fuel;
    const warningBox = document.getElementById('support-warning');
    warningBox.textContent = (data.warnings || []).join(' ');
    warningBox.classList.toggle('hidden', !(data.warnings || []).length);
    emptyResult.classList.add('hidden');
    resultContent.classList.remove('hidden');
  } catch (error) { statusText.textContent = error.message; }
  finally { button.disabled = false; button.querySelector('span').textContent = 'Estimate car price'; }
});

document.getElementById('reset-button').addEventListener('click', () => {
  form.reset();
  modelSelect.disabled = true;
  fillSelect(modelSelect, [], 'Choose a brand first');
  yearSelect.value = '2015';
  document.getElementById('kilometers').value = '65000';
  resultContent.classList.add('hidden');
  document.getElementById('support-warning').classList.add('hidden');
  emptyResult.classList.remove('hidden');
  statusText.textContent = '';
  document.getElementById('estimator').scrollIntoView({behavior:'smooth'});
});
loadOptions();
