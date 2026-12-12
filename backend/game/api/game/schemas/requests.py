from pydantic import BaseModel, Field


class BuyItemRequestSchema(BaseModel):
    quantity: int = Field(gt=0, strict=True)
