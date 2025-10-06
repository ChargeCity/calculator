from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid


class ChargerCosts(BaseModel):
    quantity: int = Field(ge=0, description="Number of chargers")
    unit_cost: float = Field(ge=0, description="Cost per charger in USD")


class EquipmentCosts(BaseModel):
    level2_chargers: ChargerCosts
    level3_chargers: ChargerCosts
    transformer: float = Field(ge=0, description="Transformer cost in USD")
    electrical_infrastructure: float = Field(ge=0, description="Electrical infrastructure cost in USD")
    networking_software: float = Field(ge=0, description="Networking and software cost in USD")


class InstallationCosts(BaseModel):
    site_preparation: float = Field(ge=0, description="Site preparation cost in USD")
    electrical_installation: float = Field(ge=0, description="Electrical installation cost in USD")
    permits: float = Field(ge=0, description="Permits and approvals cost in USD")
    labor_costs: float = Field(ge=0, description="Labor costs in USD")


class OperatingCosts(BaseModel):
    electricity_cost_per_kwh: float = Field(gt=0, description="Electricity cost per kWh in USD")
    maintenance: float = Field(ge=0, description="Annual maintenance cost in USD")
    network_fees: float = Field(ge=0, description="Annual network fees in USD")
    insurance: float = Field(ge=0, description="Annual insurance cost in USD")
    land_lease: float = Field(ge=0, description="Annual land lease/rent in USD")


class PricingStrategy(BaseModel):
    level2_rate: float = Field(gt=0, description="Level 2 charging rate per kWh in USD")
    level3_rate: float = Field(gt=0, description="Level 3 charging rate per kWh in USD")
    membership_fee: float = Field(ge=0, description="Monthly membership fee in USD")


class UsageProjections(BaseModel):
    daily_sessions_level2: int = Field(ge=0, description="Daily Level 2 charging sessions")
    daily_sessions_level3: int = Field(ge=0, description="Daily Level 3 charging sessions")
    avg_session_duration: float = Field(gt=0, description="Average session duration in hours")
    avg_energy_per_session: float = Field(gt=0, description="Average energy per session in kWh")
    growth_rate: float = Field(ge=0, le=100, description="Annual growth rate percentage")


class Timeline(BaseModel):
    analysis_years: int = Field(ge=1, le=20, description="Number of years for analysis")


class YearlyProjection(BaseModel):
    year: int
    revenue: float
    costs: float
    profit: float


class MonthlyBreakdown(BaseModel):
    month: str
    revenue: float
    costs: float
    profit: float


class CostBreakdown(BaseModel):
    equipment: float
    installation: float
    operating_annual: float
    electricity_annual: float


class CalculationResults(BaseModel):
    total_investment: float
    roi: float  # percentage
    payback_period: float  # years
    five_year_profit: float
    annual_revenue: float
    annual_costs: float
    annual_profit: float
    yearly_projections: List[YearlyProjection]
    monthly_breakdown: List[MonthlyBreakdown]
    cost_breakdown: CostBreakdown


class EVCalculationInput(BaseModel):
    name: str = Field(min_length=1, max_length=100, description="Name for this calculation")
    equipment_costs: EquipmentCosts
    installation_costs: InstallationCosts
    operating_costs: OperatingCosts
    pricing_strategy: PricingStrategy
    usage_projections: UsageProjections
    timeline: Timeline
    base_currency: str = Field(default="USD", description="Base currency for calculations")
    location: Optional[str] = Field(None, max_length=100, description="Location for the charging station")


class EVCalculation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Input Data
    equipment_costs: EquipmentCosts
    installation_costs: InstallationCosts
    operating_costs: OperatingCosts
    pricing_strategy: PricingStrategy
    usage_projections: UsageProjections
    timeline: Timeline
    base_currency: str
    location: Optional[str]
    
    # Calculated Results
    results: CalculationResults


class EVCalculationSummary(BaseModel):
    id: str
    name: str
    created_at: datetime
    updated_at: datetime
    roi: float
    total_investment: float
    payback_period: float
    base_currency: str


class ExchangeRates(BaseModel):
    base: str = "USD"
    rates: dict = Field(description="Currency exchange rates with USD as base")
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Currency(BaseModel):
    code: str
    name: str
    symbol: str