# EV Charging Station ROI Calculator - API Contracts

## Backend Implementation Plan

### 1. API Endpoints

#### A. Calculation Endpoints
```
POST /api/calculations
- Create and save a new calculation
- Input: cost data, revenue data, user preferences
- Output: calculation results + saved calculation ID

GET /api/calculations/{id}
- Retrieve a saved calculation
- Output: complete calculation with results

PUT /api/calculations/{id}  
- Update existing calculation
- Input: updated cost/revenue data
- Output: updated calculation results

DELETE /api/calculations/{id}
- Delete a saved calculation

GET /api/calculations
- List user's saved calculations (with pagination)
- Output: list of calculation summaries
```

#### B. Currency & Exchange Rate Endpoints
```
GET /api/exchange-rates
- Get current exchange rates for all supported currencies
- Output: currency rates object with base USD

GET /api/currencies
- Get list of supported currencies
- Output: currency list with symbols and names
```

#### C. Export Endpoints
```
POST /api/calculations/{id}/export/pdf
- Generate PDF report for calculation
- Output: PDF file download

POST /api/calculations/{id}/export/excel  
- Generate Excel spreadsheet for calculation
- Output: Excel file download
```

### 2. Database Models

#### A. Calculation Model
```python
class EVCalculation(BaseModel):
    id: str
    name: str  # User-given name for calculation
    created_at: datetime
    updated_at: datetime
    
    # Cost Data
    equipment_costs: EquipmentCosts
    installation_costs: InstallationCosts  
    operating_costs: OperatingCosts
    
    # Revenue Data
    pricing_strategy: PricingStrategy
    usage_projections: UsageProjections
    timeline: Timeline
    
    # Currency & Location
    base_currency: str  # USD, EUR, etc.
    location: Optional[str]  # For location-based adjustments
    
    # Results (calculated)
    results: CalculationResults
```

#### B. Supporting Models
```python
class EquipmentCosts(BaseModel):
    level2_chargers: ChargerCosts
    level3_chargers: ChargerCosts  
    transformer: float
    electrical_infrastructure: float
    networking_software: float

class InstallationCosts(BaseModel):
    site_preparation: float
    electrical_installation: float
    permits: float
    labor_costs: float

class OperatingCosts(BaseModel):
    electricity_cost_per_kwh: float
    maintenance: float
    network_fees: float
    insurance: float
    land_lease: float

class ChargerCosts(BaseModel):
    quantity: int
    unit_cost: float

class PricingStrategy(BaseModel):
    level2_rate: float  # per kWh
    level3_rate: float  # per kWh  
    membership_fee: float  # monthly

class UsageProjections(BaseModel):
    daily_sessions_level2: int
    daily_sessions_level3: int
    avg_session_duration: float  # hours
    avg_energy_per_session: float  # kWh
    growth_rate: float  # annual % growth

class Timeline(BaseModel):
    analysis_years: int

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
```

### 3. Business Logic Implementation

#### A. ROI Calculation Engine
- Move logic from `mockData.js` to Python backend
- Implement proper currency conversion
- Add sensitivity analysis capabilities
- Include tax implications and depreciation

#### B. Exchange Rate Integration  
- Integrate with real exchange rate API (e.g., exchangerate-api.io)
- Cache rates with TTL
- Fallback to static rates if API unavailable

#### C. Validation & Error Handling
- Input validation for all cost/revenue data
- Business rule validation (e.g., positive numbers, realistic ranges)
- Comprehensive error responses

### 4. Data Currently Mocked in Frontend

#### From `mockData.js`:
- **Equipment cost calculations** - Level 2/3 charger totals
- **Total investment calculation** - Equipment + installation costs  
- **Annual revenue projections** - Based on usage and pricing
- **Operating cost calculations** - Including electricity costs
- **ROI and payback calculations** - All financial metrics
- **5-year profit projections** - With growth rate assumptions
- **Monthly breakdowns** - Revenue/cost/profit by month
- **Exchange rate conversions** - Static mock rates

### 5. Frontend Integration Plan

#### A. Replace Mock Data Usage
```javascript
// Current: getMockCalculation(costData, revenueData)
// New: POST /api/calculations with costData + revenueData

// Current: Static mock exchange rates in CurrencyContext
// New: GET /api/exchange-rates on app load

// Current: Frontend-only calculations in useEffect
// New: API calls trigger calculations on backend
```

#### B. State Management Updates
- Replace local calculation state with API responses
- Add loading states for API calls
- Implement optimistic updates for better UX
- Add error handling and retry logic

#### C. New Features Enabled by Backend
- **Save/Load Calculations**: Persistent storage
- **Real Exchange Rates**: Live currency conversion  
- **Export Reports**: PDF/Excel generation
- **Calculation History**: Track multiple scenarios
- **Validation**: Server-side business rules

### 6. Integration Steps

1. **Phase 1**: Core calculation endpoints
2. **Phase 2**: Exchange rate integration  
3. **Phase 3**: Save/load functionality
4. **Phase 4**: Export features
5. **Phase 5**: Frontend integration
6. **Phase 6**: Remove mock data

### 7. API Response Examples

#### Calculation Response
```json
{
  "id": "calc_123",
  "name": "Downtown Station Scenario 1", 
  "results": {
    "total_investment": 145000,
    "roi": 23.5,
    "payback_period": 4.2,
    "five_year_profit": 156000,
    "currency": "USD"
  },
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### Exchange Rates Response  
```json
{
  "base": "USD",
  "rates": {
    "EUR": 0.85,
    "GBP": 0.73,
    "CAD": 1.35
  },
  "updated_at": "2024-01-15T08:00:00Z"
}
```

This contracts file will guide the seamless backend implementation and frontend integration.