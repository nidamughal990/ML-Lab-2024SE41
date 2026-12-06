from pydantic import BaseModel, Field

class PredictionRequest(BaseModel):
    brand: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=120)
    condition: str = Field(pattern=r'^(New|Used)$')
    fuel: str = Field(min_length=1, max_length=40)
    year: int = Field(ge=1915, le=2020)
    kilometers: float = Field(ge=0, le=1_000_000)

class PredictionResponse(BaseModel):
    predicted_price_lakh: float
    predicted_price_pkr: int
    currency: str = 'PKR'
    note: str
    warnings: list[str] = Field(default_factory=list)
