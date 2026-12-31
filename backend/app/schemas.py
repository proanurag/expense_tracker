from pydantic import BaseModel, Field, field_validator
from datetime import date, datetime

class ProjectSchema(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Project name cannot be blank")
        return value


class ExpenseSchema(BaseModel):
    amount: float
    type: str
    name: str
    description: str = ""
    date: datetime | None = None


class SanctionedAmountSchema(BaseModel):
    amount: float
    sanction_date: date | None = None