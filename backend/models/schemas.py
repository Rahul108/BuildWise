from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class BillType(str, Enum):
    ELECTRICITY = "electricity"
    GAS = "gas"
    WATER = "water"
    MAINTENANCE = "maintenance"


class TaxType(str, Enum):
    PROPERTY_TAX = "property_tax"
    SERVICE_CHARGE = "service_charge"
    VAT = "vat"


class Currency(str, Enum):
    USD = "USD"  # US Dollar
    EUR = "EUR"  # Euro
    GBP = "GBP"  # British Pound
    INR = "INR"  # Indian Rupee
    BDT = "BDT"  # Bangladeshi Taka
    JPY = "JPY"  # Japanese Yen
    CNY = "CNY"  # Chinese Yuan
    AUD = "AUD"  # Australian Dollar
    CAD = "CAD"  # Canadian Dollar
    CHF = "CHF"  # Swiss Franc
    AED = "AED"  # UAE Dirham


class BuildingBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    address: str = Field(..., min_length=1)
    total_floors: int = Field(..., gt=0)
    total_flats: int = Field(..., gt=0)


class BuildingCreate(BuildingBase):
    pass


class Building(BuildingBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class FlatBase(BaseModel):
    building_id: str
    flat_number: str = Field(..., min_length=1)
    floor: int = Field(..., ge=0)
    area_sqft: float = Field(..., gt=0)
    bedrooms: int = Field(..., ge=0)
    rent_amount: float = Field(..., ge=0)


class FlatCreate(FlatBase):
    pass


class Flat(FlatBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class TenantBase(BaseModel):
    flat_id: str
    name: str = Field(..., min_length=1)
    email: str
    phone: str
    lease_start: datetime
    lease_end: datetime
    deposit_amount: float = Field(..., ge=0)


class TenantCreate(TenantBase):
    pass


class Tenant(TenantBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class UtilityBillBase(BaseModel):
    flat_id: str
    bill_type: BillType
    billing_period_start: datetime
    billing_period_end: datetime
    units_consumed: float = Field(..., ge=0)
    rate_per_unit: float = Field(..., ge=0)


class UtilityBillCreate(UtilityBillBase):
    pass


class UtilityBill(UtilityBillBase):
    id: str
    total_amount: float
    created_at: datetime

    class Config:
        from_attributes = True


class TaxBase(BaseModel):
    building_id: str
    tax_type: TaxType
    tax_period_start: datetime
    tax_period_end: datetime
    base_amount: float = Field(..., ge=0)
    tax_rate: float = Field(..., ge=0, le=100)


class TaxCreate(TaxBase):
    pass


class Tax(TaxBase):
    id: str
    tax_amount: float
    total_amount: float
    created_at: datetime

    class Config:
        from_attributes = True


class AIQueryRequest(BaseModel):
    query: str = Field(..., min_length=1)
    currency: Optional[Currency] = Field(default=Currency.USD, description="Currency format for financial calculations")
    context: Optional[dict] = None


class AIQueryResponse(BaseModel):
    answer: str
    intent: str
    tool_called: Optional[str] = None
    result: Optional[dict] = None
    sources: Optional[List[str]] = None
