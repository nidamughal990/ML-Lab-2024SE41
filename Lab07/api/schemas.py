from pydantic import BaseModel, Field, field_validator

class PredictionRequest(BaseModel):
    brand: str = Field(min_length=1)
    model: str = Field(min_length=1)
    condition: str
    fuel: str
    registered_city: str
    transaction_type: str
    year: int
    km_driven: float = Field(ge=0)

    @field_validator("year")
    @classmethod
    def valid_year(cls, value):
        if not 1900 <= value <= 2100:
            raise ValueError("Enter a valid manufacturing year.")
        return value
