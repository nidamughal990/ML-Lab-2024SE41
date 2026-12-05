from pydantic import BaseModel, Field
from typing import Literal

CarModel = Literal[
    "Alto", "City IVTEC", "Civic", "Corolla GLI", "Cultus VXR", "Mehran VXR"
]
FuelType = Literal["Petrol", "CNG"]

class PredictionRequest(BaseModel):
    model: CarModel
    year: int = Field(ge=2005, le=2018)
    kilometers: int = Field(ge=1000, le=300000)
    fuel: FuelType

class PredictionResponse(BaseModel):
    predicted_price_lakh: float
    predicted_price_pkr: int
    currency: str = "PKR"
    note: str
