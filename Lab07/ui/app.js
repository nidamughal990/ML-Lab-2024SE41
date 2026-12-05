const modelSelect = document.getElementById("model");
const fuelSelect = document.getElementById("fuel");
const form = document.getElementById("prediction-form");
const statusText = document.getElementById("status");
const result = document.getElementById("result");
const button = document.getElementById("submit-button");

async function loadOptions() {
  try {
    const response = await fetch("/options");
    if (!response.ok) throw new Error("Could not load input options.");
    const options = await response.json();
    options.models.forEach(value => modelSelect.add(new Option(value, value)));
    options.fuel_types.forEach(value => fuelSelect.add(new Option(value, value)));
  } catch (error) {
    statusText.textContent = error.message;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  result.classList.add("hidden");
  statusText.textContent = "";
  button.disabled = true;
  button.textContent = "Calculating...";

  const payload = {
    model: modelSelect.value,
    year: Number(document.getElementById("year").value),
    kilometers: Number(document.getElementById("kilometers").value),
    fuel: fuelSelect.value
  };

  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Prediction request failed.");
    document.getElementById("price-lakh").textContent =
      `PKR ${data.predicted_price_lakh.toFixed(2)} lakh`;
    document.getElementById("price-pkr").textContent =
      `Approximately PKR ${data.predicted_price_pkr.toLocaleString("en-PK")}`;
    result.classList.remove("hidden");
  } catch (error) {
    statusText.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "Predict price";
  }
});

loadOptions();
