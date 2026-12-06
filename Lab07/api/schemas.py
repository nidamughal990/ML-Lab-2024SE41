from pydantic import BaseModel, Field, model_validator

class PredictionRequest(BaseModel):
    brand: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=120)
    condition: str = Field(pattern=r'^(New|Used)$')
    fuel: str = Field(min_length=1, max_length=40)
    city: str = Field(min_length=1, max_length=100)
    transaction_type: str = Field(min_length=1, max_length=40)
    year: int = Field(ge=1915, le=2020)
    kilometers: float = Field(ge=0, le=1_000_000)

    @model_validator(mode='after')
    def new_car_has_zero_mileage(self):
        if self.condition == 'New': self.kilometers = 0
        return self

class PredictionResponse(BaseModel):
    predicted_price_lakh: float
    predicted_price_pkr: int
    price_range_low_lakh: float
    price_range_high_lakh: float
    price_range_low_pkr: int
    price_range_high_pkr: int
    currency: str = 'PKR'
    note: str
    warnings: list[str] = Field(default_factory=list)
