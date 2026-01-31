from typing import Dict, List
import uuid
from datetime import datetime
from models.schemas import *


class InMemoryDatabase:
    def __init__(self):
        self.buildings: Dict[str, Building] = {}
        self.flats: Dict[str, Flat] = {}
        self.tenants: Dict[str, Tenant] = {}
        self.utility_bills: Dict[str, UtilityBill] = {}
        self.taxes: Dict[str, Tax] = {}
    
    def create_building(self, building: BuildingCreate) -> Building:
        building_id = str(uuid.uuid4())
        new_building = Building(
            id=building_id,
            created_at=datetime.utcnow(),
            **building.model_dump()
        )
        self.buildings[building_id] = new_building
        return new_building
    
    def get_building(self, building_id: str) -> Building:
        return self.buildings.get(building_id)
    
    def list_buildings(self) -> List[Building]:
        return list(self.buildings.values())
    
    def create_flat(self, flat: FlatCreate) -> Flat:
        flat_id = str(uuid.uuid4())
        new_flat = Flat(
            id=flat_id,
            created_at=datetime.utcnow(),
            **flat.model_dump()
        )
        self.flats[flat_id] = new_flat
        return new_flat
    
    def get_flat(self, flat_id: str) -> Flat:
        return self.flats.get(flat_id)
    
    def list_flats(self, building_id: str = None) -> List[Flat]:
        if building_id:
            return [f for f in self.flats.values() if f.building_id == building_id]
        return list(self.flats.values())
    
    def create_tenant(self, tenant: TenantCreate) -> Tenant:
        tenant_id = str(uuid.uuid4())
        new_tenant = Tenant(
            id=tenant_id,
            created_at=datetime.utcnow(),
            **tenant.model_dump()
        )
        self.tenants[tenant_id] = new_tenant
        return new_tenant
    
    def get_tenant(self, tenant_id: str) -> Tenant:
        return self.tenants.get(tenant_id)
    
    def list_tenants(self, flat_id: str = None) -> List[Tenant]:
        if flat_id:
            return [t for t in self.tenants.values() if t.flat_id == flat_id]
        return list(self.tenants.values())
    
    def create_utility_bill(self, bill: UtilityBillCreate) -> UtilityBill:
        bill_id = str(uuid.uuid4())
        total = bill.units_consumed * bill.rate_per_unit
        new_bill = UtilityBill(
            id=bill_id,
            total_amount=total,
            created_at=datetime.utcnow(),
            **bill.model_dump()
        )
        self.utility_bills[bill_id] = new_bill
        return new_bill
    
    def get_utility_bill(self, bill_id: str) -> UtilityBill:
        return self.utility_bills.get(bill_id)
    
    def list_utility_bills(self, flat_id: str = None) -> List[UtilityBill]:
        if flat_id:
            return [b for b in self.utility_bills.values() if b.flat_id == flat_id]
        return list(self.utility_bills.values())
    
    def create_tax(self, tax: TaxCreate) -> Tax:
        tax_id = str(uuid.uuid4())
        tax_amount = (tax.base_amount * tax.tax_rate) / 100
        total = tax.base_amount + tax_amount
        new_tax = Tax(
            id=tax_id,
            tax_amount=tax_amount,
            total_amount=total,
            created_at=datetime.utcnow(),
            **tax.model_dump()
        )
        self.taxes[tax_id] = new_tax
        return new_tax
    
    def get_tax(self, tax_id: str) -> Tax:
        return self.taxes.get(tax_id)
    
    def list_taxes(self, building_id: str = None) -> List[Tax]:
        if building_id:
            return [t for t in self.taxes.values() if t.building_id == building_id]
        return list(self.taxes.values())


db = InMemoryDatabase()
