from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from models.schemas import *
from database import db
from core.rag import initialize_rag_with_sample_data
from core.agent import SimpleLLMAgent

app = FastAPI(
    title="BuildWise API",
    description="AI-Powered Building Cost & Rent Management System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_pipeline = initialize_rag_with_sample_data()
agent = SimpleLLMAgent(rag_pipeline=rag_pipeline)


@app.get("/")
def root():
    return {
        "message": "BuildWise API",
        "version": "1.0.0",
        "status": "running"
    }


@app.post("/buildings/", response_model=Building)
def create_building(building: BuildingCreate):
    return db.create_building(building)


@app.get("/buildings/", response_model=List[Building])
def list_buildings():
    return db.list_buildings()


@app.get("/buildings/{building_id}", response_model=Building)
def get_building(building_id: str):
    building = db.get_building(building_id)
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    return building


@app.post("/flats/", response_model=Flat)
def create_flat(flat: FlatCreate):
    building = db.get_building(flat.building_id)
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    return db.create_flat(flat)


@app.get("/flats/", response_model=List[Flat])
def list_flats(building_id: str = None):
    return db.list_flats(building_id)


@app.get("/flats/{flat_id}", response_model=Flat)
def get_flat(flat_id: str):
    flat = db.get_flat(flat_id)
    if not flat:
        raise HTTPException(status_code=404, detail="Flat not found")
    return flat


@app.post("/tenants/", response_model=Tenant)
def create_tenant(tenant: TenantCreate):
    flat = db.get_flat(tenant.flat_id)
    if not flat:
        raise HTTPException(status_code=404, detail="Flat not found")
    return db.create_tenant(tenant)


@app.get("/tenants/", response_model=List[Tenant])
def list_tenants(flat_id: str = None):
    return db.list_tenants(flat_id)


@app.get("/tenants/{tenant_id}", response_model=Tenant)
def get_tenant(tenant_id: str):
    tenant = db.get_tenant(tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return tenant


@app.post("/utility-bills/", response_model=UtilityBill)
def create_utility_bill(bill: UtilityBillCreate):
    flat = db.get_flat(bill.flat_id)
    if not flat:
        raise HTTPException(status_code=404, detail="Flat not found")
    return db.create_utility_bill(bill)


@app.get("/utility-bills/", response_model=List[UtilityBill])
def list_utility_bills(flat_id: str = None):
    return db.list_utility_bills(flat_id)


@app.get("/utility-bills/{bill_id}", response_model=UtilityBill)
def get_utility_bill(bill_id: str):
    bill = db.get_utility_bill(bill_id)
    if not bill:
        raise HTTPException(status_code=404, detail="Utility bill not found")
    return bill


@app.post("/taxes/", response_model=Tax)
def create_tax(tax: TaxCreate):
    building = db.get_building(tax.building_id)
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    return db.create_tax(tax)


@app.get("/taxes/", response_model=List[Tax])
def list_taxes(building_id: str = None):
    return db.list_taxes(building_id)


@app.get("/taxes/{tax_id}", response_model=Tax)
def get_tax(tax_id: str):
    tax = db.get_tax(tax_id)
    if not tax:
        raise HTTPException(status_code=404, detail="Tax record not found")
    return tax


@app.post("/ai/query", response_model=AIQueryResponse)
def ai_query(request: AIQueryRequest):
    result = agent.process_query(request.query)
    
    return AIQueryResponse(
        answer=result["answer"],
        intent=result["intent"],
        tool_called=result.get("tool_called"),
        result=result.get("tool_result"),
        sources=result.get("sources")
    )


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "rag_initialized": rag_pipeline is not None,
        "agent_initialized": agent is not None
    }
