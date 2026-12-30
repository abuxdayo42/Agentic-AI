from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class ProductSearchInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    query: str = Field(min_length=2, max_length=100)


class InventoryInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    product_id: str = Field(min_length=1, max_length=30)
    quantity: int = Field(gt=0, le=1000)


class SupplierQuoteInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    product_id: str = Field(min_length=1, max_length=30)
    quantity: int = Field(gt=0, le=1000)


class CalculateTotalInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    unit_price: float = Field(gt=0)
    quantity: int = Field(gt=0, le=1000)


class PurchaseRequestInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    product_id: str
    quantity: int = Field(gt=0, le=1000)
    unit_price: float = Field(gt=0)
    supplier_id: str
