from typing import Dict, List
from datetime import datetime
import calendar
from ..models.calculation import (
    EVCalculationInput, CalculationResults, YearlyProjection, 
    MonthlyBreakdown, CostBreakdown
)


class CalculationEngine:
    """Core calculation engine for EV charging station ROI analysis"""
    
    def __init__(self):
        pass
    
    def calculate_roi(self, input_data: EVCalculationInput) -> CalculationResults:
        """Calculate complete ROI analysis for EV charging station"""
        
        # Calculate total equipment costs
        level2_total = (
            input_data.equipment_costs.level2_chargers.quantity * 
            input_data.equipment_costs.level2_chargers.unit_cost
        )
        level3_total = (
            input_data.equipment_costs.level3_chargers.quantity * 
            input_data.equipment_costs.level3_chargers.unit_cost
        )
        
        total_equipment_cost = (
            level2_total + level3_total + 
            input_data.equipment_costs.transformer +
            input_data.equipment_costs.electrical_infrastructure +
            input_data.equipment_costs.networking_software
        )
        
        # Calculate total installation costs
        total_installation_cost = (
            input_data.installation_costs.site_preparation +
            input_data.installation_costs.electrical_installation +
            input_data.installation_costs.permits +
            input_data.installation_costs.labor_costs
        )
        
        # Calculate total investment
        total_investment = total_equipment_cost + total_installation_cost
        
        # Calculate annual operating costs (excluding electricity)
        annual_operating_costs = (
            input_data.operating_costs.maintenance +
            input_data.operating_costs.network_fees +
            input_data.operating_costs.insurance +
            input_data.operating_costs.land_lease
        )
        
        # Calculate daily revenue
        daily_level2_revenue = (
            input_data.usage_projections.daily_sessions_level2 * 
            input_data.usage_projections.avg_energy_per_session * 
            input_data.pricing_strategy.level2_rate
        )
        
        daily_level3_revenue = (
            input_data.usage_projections.daily_sessions_level3 * 
            input_data.usage_projections.avg_energy_per_session * 
            input_data.pricing_strategy.level3_rate
        )
        
        # Calculate annual charging revenue
        annual_charging_revenue = (daily_level2_revenue + daily_level3_revenue) * 365
        
        # Calculate annual membership revenue
        total_daily_sessions = (
            input_data.usage_projections.daily_sessions_level2 + 
            input_data.usage_projections.daily_sessions_level3
        )
        # Estimate unique users (assuming some users charge multiple times per month)
        estimated_monthly_users = max(1, int(total_daily_sessions * 30 * 0.3))  # 30% unique users
        annual_membership_revenue = (
            input_data.pricing_strategy.membership_fee * 12 * estimated_monthly_users
        )
        
        base_annual_revenue = annual_charging_revenue + annual_membership_revenue
        
        # Calculate annual electricity costs
        total_daily_energy = (
            total_daily_sessions * input_data.usage_projections.avg_energy_per_session
        )
        annual_electricity_cost = (
            total_daily_energy * 365 * input_data.operating_costs.electricity_cost_per_kwh
        )
        
        # Calculate base annual profit (year 1)
        base_annual_profit = base_annual_revenue - annual_operating_costs - annual_electricity_cost
        
        # Calculate multi-year projections with growth
        yearly_projections = []
        total_profit = 0
        growth_rate = input_data.usage_projections.growth_rate / 100
        
        for year in range(1, input_data.timeline.analysis_years + 1):
            year_revenue = base_annual_revenue * (1 + growth_rate) ** (year - 1)
            year_electricity_cost = annual_electricity_cost * (1 + growth_rate) ** (year - 1)
            year_profit = year_revenue - annual_operating_costs - year_electricity_cost
            
            yearly_projections.append(YearlyProjection(
                year=year,
                revenue=round(year_revenue, 2),
                costs=round(annual_operating_costs + year_electricity_cost, 2),
                profit=round(year_profit, 2)
            ))
            
            total_profit += year_profit
        
        # Calculate ROI and payback period
        roi = (total_profit / total_investment * 100) if total_investment > 0 else 0
        payback_period = (total_investment / base_annual_profit) if base_annual_profit > 0 else 0
        
        # Calculate monthly breakdown for first year
        monthly_breakdown = []
        monthly_revenue = base_annual_revenue / 12
        monthly_costs = (annual_operating_costs + annual_electricity_cost) / 12
        monthly_profit = base_annual_profit / 12
        
        for month_num in range(1, 13):
            month_name = calendar.month_abbr[month_num]
            monthly_breakdown.append(MonthlyBreakdown(
                month=month_name,
                revenue=round(monthly_revenue, 2),
                costs=round(monthly_costs, 2),
                profit=round(monthly_profit, 2)
            ))
        
        # Create cost breakdown
        cost_breakdown = CostBreakdown(
            equipment=round(total_equipment_cost, 2),
            installation=round(total_installation_cost, 2),
            operating_annual=round(annual_operating_costs, 2),
            electricity_annual=round(annual_electricity_cost, 2)
        )
        
        return CalculationResults(
            total_investment=round(total_investment, 2),
            roi=round(roi, 1),
            payback_period=round(payback_period, 1),
            five_year_profit=round(total_profit, 2),
            annual_revenue=round(base_annual_revenue, 2),
            annual_costs=round(annual_operating_costs + annual_electricity_cost, 2),
            annual_profit=round(base_annual_profit, 2),
            yearly_projections=yearly_projections,
            monthly_breakdown=monthly_breakdown,
            cost_breakdown=cost_breakdown
        )
    
    def validate_inputs(self, input_data: EVCalculationInput) -> List[str]:
        """Validate business rules for input data"""
        errors = []
        
        # Check if at least one type of charger is specified
        if (input_data.equipment_costs.level2_chargers.quantity == 0 and 
            input_data.equipment_costs.level3_chargers.quantity == 0):
            errors.append("At least one charger (Level 2 or Level 3) must be specified")
        
        # Check if usage projections make sense with number of chargers
        total_chargers = (
            input_data.equipment_costs.level2_chargers.quantity +
            input_data.equipment_costs.level3_chargers.quantity
        )
        total_daily_sessions = (
            input_data.usage_projections.daily_sessions_level2 +
            input_data.usage_projections.daily_sessions_level3
        )
        
        # Assume max 8 sessions per charger per day (3-hour average turnaround)
        max_daily_sessions = total_chargers * 8
        if total_daily_sessions > max_daily_sessions:
            errors.append(
                f"Daily sessions ({total_daily_sessions}) exceed realistic capacity "
                f"for {total_chargers} chargers (max: {max_daily_sessions})"
            )
        
        # Check pricing reasonableness
        if input_data.pricing_strategy.level3_rate <= input_data.pricing_strategy.level2_rate:
            errors.append("Level 3 charging rate should be higher than Level 2 rate")
        
        # Check if electricity cost is reasonable compared to charging rates
        if (input_data.operating_costs.electricity_cost_per_kwh >= 
            min(input_data.pricing_strategy.level2_rate, input_data.pricing_strategy.level3_rate)):
            errors.append("Electricity cost per kWh should be lower than charging rates")
        
        return errors