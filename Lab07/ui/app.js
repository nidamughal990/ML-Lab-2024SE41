const brandSelect = document.getElementById('brand');
const modelSelect = document.getElementById('model');
const fuelSelect = document.getElementById('fuel');
const citySelect = document.getElementById('city');
const yearSelect = document.getElementById('year');
const kmInput = document.getElementById('kilometers');
const form = document.getElementById('prediction-form');
const statusText = document.getElementById('status');
const button = document.getElementById('submit-button');
const emptyResult = document.getElementById('result-empty');
const resultContent = document.getElementById('result-content');
let catalogue = null;
function fillSelect(select, values, placeholder) { select.innerHTML=''; select.add(new Option(placeholder,'')); values.forEach(v=>select.add(new Option(v,v))); }
function updateMileageMode() {
  const isNew = document.querySelector('input[name="condition"]:checked').value === 'New';
  if (isNew) { kmInput.value = '0'; kmInput.disabled = true; kmInput.required = false; }
  else { kmInput.disabled = false; kmInput.required = true; if (Number(kmInput.value) === 0) kmInput.value = '65000'; }
  document.getElementById('km-hint').textContent = isNew ? 'New car selected: mileage is fixed at 0 km.' : 'Enter the kilometres already driven.';
}
async function loadOptions() {
 try {
  const [or,sr]=await Promise.all([fetch('/options'),fetch('/stats')]);
  if(!or.ok) throw new Error('Car options could not be loaded. Refresh the page and try again.');
  catalogue=await or.json(); const stats=sr.ok?await sr.json():null;
  fillSelect(brandSelect,catalogue.brands,'Select a brand'); fillSelect(fuelSelect,catalogue.fuel_types,'Select fuel type');
  fillSelect(citySelect,catalogue.cities,'Select registered city');
  const [minYear,maxYear]=catalogue.year_range; fillSelect(yearSelect,Array.from({length:maxYear-minYear+1},(_,i)=>String(maxYear-i)),'Select year'); yearSelect.value='2015';
  if(stats){document.getElementById('stat-brands').textContent=stats.brands;document.getElementById('stat-models').textContent=stats.models+'+';document.getElementById('stat-records').textContent=(stats.records/1000).toFixed(1)+'K';}
 } catch(e){statusText.textContent=e.message;}
}
brandSelect.addEventListener('change',()=>{const models=catalogue?.brand_models?.[brandSelect.value]||[];fillSelect(modelSelect,models,models.length?'Select a model / variant':'Choose a brand first');modelSelect.disabled=!models.length;statusText.textContent=models.length?`${models.length} model options available for ${brandSelect.value}.`:'';});
document.querySelectorAll('input[name="condition"]').forEach(el=>el.addEventListener('change',updateMileageMode));
form.addEventListener('submit',async event=>{event.preventDefault();statusText.textContent='';emptyResult.classList.remove('hidden');resultContent.classList.add('hidden');button.disabled=true;button.querySelector('span').textContent='Calculating estimate…';
 const condition=document.querySelector('input[name="condition"]:checked').value; const payload={brand:brandSelect.value,model:modelSelect.value,condition,fuel:fuelSelect.value,city:citySelect.value,year:Number(yearSelect.value),kilometers:condition==='New'?0:Number(kmInput.value)};
 try{const response=await fetch('/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const data=await response.json();if(!response.ok)throw new Error(data.detail||'Prediction failed. Please check your details.');
 document.getElementById('price-lakh').textContent=`PKR ${data.predicted_price_lakh.toFixed(2)} lakh`;document.getElementById('price-pkr').textContent=`Approximately PKR ${data.predicted_price_pkr.toLocaleString('en-PK')}`;document.getElementById('price-range').textContent=`PKR ${data.price_range_low_lakh.toFixed(2)} – ${data.price_range_high_lakh.toFixed(2)} lakh`; document.getElementById('selected-car').textContent=`${payload.brand} ${payload.model}`;document.getElementById('selected-condition').textContent=payload.condition;document.getElementById('selected-fuel').textContent=payload.fuel;document.getElementById('selected-city').textContent=payload.city;document.getElementById('city-adjustment').textContent=data.city_adjustment_lakh===0?'City included in model':`${data.city_adjustment_lakh>0?'+':''}${data.city_adjustment_lakh.toFixed(2)} lakh`; 
 const warningBox=document.getElementById('support-warning');warningBox.textContent=(data.warnings||[]).join(' ');warningBox.classList.toggle('hidden',!(data.warnings||[]).length);emptyResult.classList.add('hidden');resultContent.classList.remove('hidden');
 }catch(e){statusText.textContent=e.message;}finally{button.disabled=false;button.querySelector('span').textContent='Estimate car price';}});
document.getElementById('reset-button').addEventListener('click',()=>{form.reset();modelSelect.disabled=true;fillSelect(modelSelect,[],'Choose a brand first');yearSelect.value='2015';kmInput.value='65000';updateMileageMode();resultContent.classList.add('hidden');document.getElementById('support-warning').classList.add('hidden');document.getElementById('city-adjustment').textContent='Included in model';emptyResult.classList.remove('hidden');statusText.textContent='';document.getElementById('estimator').scrollIntoView({behavior:'smooth'});});
updateMileageMode(); loadOptions();
