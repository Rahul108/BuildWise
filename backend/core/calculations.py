from typing import Dict, List
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP


def calculate_rent(
    base_rent: float,
    area_sqft: float,
    location_multiplier: float = 1.0,
    amenity_charge: float = 0.0
) -> Dict[str, float]:
    base = Decimal(str(base_rent))
    area = Decimal(str(area_sqft))
    loc_mult = Decimal(str(location_multiplier))
    amenity = Decimal(str(amenity_charge))
    
    total_rent = (base * loc_mult + amenity).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    return {
        "base_rent": float(base_rent),
        "area_sqft": float(area_sqft),
        "location_multiplier": float(location_multiplier),
        "amenity_charge": float(amenity_charge),
        "total_rent": float(total_rent)
    }


def calculate_utility_bill(
    units_consumed: float,
    rate_per_unit: float,
    fixed_charge: float = 0.0,
    tax_rate: float = 0.0
) -> Dict[str, float]:
    units = Decimal(str(units_consumed))
    rate = Decimal(str(rate_per_unit))
    fixed = Decimal(str(fixed_charge))
    tax = Decimal(str(tax_rate))
    
    subtotal = (units * rate + fixed).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    tax_amount = (subtotal * tax / Decimal('100')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    total = (subtotal + tax_amount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    return {
        "units_consumed": float(units_consumed),
        "rate_per_unit": float(rate_per_unit),
        "fixed_charge": float(fixed_charge),
        "subtotal": float(subtotal),
        "tax_rate": float(tax_rate),
        "tax_amount": float(tax_amount),
        "total_amount": float(total)
    }


def calculate_property_tax(
    property_value: float,
    tax_rate: float,
    exemptions: float = 0.0
) -> Dict[str, float]:
    value = Decimal(str(property_value))
    rate = Decimal(str(tax_rate))
    exempt = Decimal(str(exemptions))
    
    taxable_value = (value - exempt).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    if taxable_value < 0:
        taxable_value = Decimal('0')
    
    tax_amount = (taxable_value * rate / Decimal('100')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    return {
        "property_value": float(property_value),
        "tax_rate": float(tax_rate),
        "exemptions": float(exemptions),
        "taxable_value": float(taxable_value),
        "tax_amount": float(tax_amount)
    }


def calculate_service_charge(
    base_charge: float,
    flat_count: int,
    additional_services: List[Dict[str, float]] = None
) -> Dict[str, float]:
    base = Decimal(str(base_charge))
    count = Decimal(str(flat_count))
    
    per_flat_charge = (base / count).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    additional_total = Decimal('0')
    if additional_services:
        for service in additional_services:
            additional_total += Decimal(str(service.get('amount', 0)))
    
    total_per_flat = (per_flat_charge + additional_total).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    return {
        "base_charge": float(base_charge),
        "flat_count": flat_count,
        "per_flat_base": float(per_flat_charge),
        "additional_services_total": float(additional_total),
        "total_per_flat": float(total_per_flat)
    }


def calculate_monthly_cost_breakdown(
    rent: float,
    electricity: float,
    gas: float,
    water: float,
    maintenance: float,
    tax_share: float = 0.0
) -> Dict[str, float]:
    rent_d = Decimal(str(rent))
    elec = Decimal(str(electricity))
    gas_d = Decimal(str(gas))
    water_d = Decimal(str(water))
    maint = Decimal(str(maintenance))
    tax = Decimal(str(tax_share))
    
    total = (rent_d + elec + gas_d + water_d + maint + tax).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    
    return {
        "rent": float(rent),
        "electricity": float(electricity),
        "gas": float(gas),
        "water": float(water),
        "maintenance": float(maintenance),
        "tax_share": float(tax_share),
        "total_monthly_cost": float(total)
    }


AVAILABLE_TOOLS = {
    "calculate_rent": {
        "function": calculate_rent,
        "description": "Calculate total rent based on base rent, area, location multiplier, and amenities",
        "parameters": {
            "base_rent": {"type": "float", "required": True},
            "area_sqft": {"type": "float", "required": True},
            "location_multiplier": {"type": "float", "required": False, "default": 1.0},
            "amenity_charge": {"type": "float", "required": False, "default": 0.0}
        }
    },
    "calculate_utility_bill": {
        "function": calculate_utility_bill,
        "description": "Calculate utility bill based on units consumed, rate, and taxes",
        "parameters": {
            "units_consumed": {"type": "float", "required": True},
            "rate_per_unit": {"type": "float", "required": True},
            "fixed_charge": {"type": "float", "required": False, "default": 0.0},
            "tax_rate": {"type": "float", "required": False, "default": 0.0}
        }
    },
    "calculate_property_tax": {
        "function": calculate_property_tax,
        "description": "Calculate property tax based on property value and tax rate",
        "parameters": {
            "property_value": {"type": "float", "required": True},
            "tax_rate": {"type": "float", "required": True},
            "exemptions": {"type": "float", "required": False, "default": 0.0}
        }
    },
    "calculate_service_charge": {
        "function": calculate_service_charge,
        "description": "Calculate per-flat service charge based on base charge and flat count",
        "parameters": {
            "base_charge": {"type": "float", "required": True},
            "flat_count": {"type": "int", "required": True},
            "additional_services": {"type": "list", "required": False, "default": None}
        }
    },
    "calculate_monthly_cost_breakdown": {
        "function": calculate_monthly_cost_breakdown,
        "description": "Calculate total monthly cost breakdown including all expenses",
        "parameters": {
            "rent": {"type": "float", "required": True},
            "electricity": {"type": "float", "required": True},
            "gas": {"type": "float", "required": True},
            "water": {"type": "float", "required": True},
            "maintenance": {"type": "float", "required": True},
            "tax_share": {"type": "float", "required": False, "default": 0.0}
        }
    }
}
