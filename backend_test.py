#!/usr/bin/env python3
"""
Comprehensive Backend API Test Suite for EV Charging Station ROI Calculator
Tests all endpoints with realistic data scenarios
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Any

# Configuration
BASE_URL = "https://charge-profit.preview.emergentagent.com/api"
TIMEOUT = 30

class EVChargingAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.session = requests.Session()
        self.session.timeout = TIMEOUT
        self.test_results = []
        self.created_calculation_id = None
        
    def log_test(self, test_name: str, success: bool, details: str = "", response_data: Any = None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat(),
            "response_data": response_data
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {details}")
        
    def test_health_check(self):
        """Test GET /api/ - Health check endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/")
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "version" in data:
                    self.log_test("Health Check", True, f"API is running - {data['message']}", data)
                else:
                    self.log_test("Health Check", False, "Response missing required fields", data)
            else:
                self.log_test("Health Check", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test("Health Check", False, f"Request failed: {str(e)}")
    
    def test_exchange_rates(self):
        """Test GET /api/exchange-rates - Get current exchange rates"""
        try:
            response = self.session.get(f"{self.base_url}/exchange-rates")
            
            if response.status_code == 200:
                data = response.json()
                if "base" in data and "rates" in data and "updated_at" in data:
                    rates_count = len(data["rates"])
                    self.log_test("Exchange Rates", True, f"Retrieved {rates_count} exchange rates", data)
                else:
                    self.log_test("Exchange Rates", False, "Response missing required fields", data)
            else:
                self.log_test("Exchange Rates", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test("Exchange Rates", False, f"Request failed: {str(e)}")
    
    def test_currencies(self):
        """Test GET /api/currencies - Get supported currencies"""
        try:
            response = self.session.get(f"{self.base_url}/currencies")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    # Check if currencies have required fields
                    first_currency = data[0]
                    if "code" in first_currency and "name" in first_currency and "symbol" in first_currency:
                        self.log_test("Supported Currencies", True, f"Retrieved {len(data)} currencies", data)
                    else:
                        self.log_test("Supported Currencies", False, "Currency objects missing required fields", data)
                else:
                    self.log_test("Supported Currencies", False, "Empty or invalid currency list", data)
            else:
                self.log_test("Supported Currencies", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test("Supported Currencies", False, f"Request failed: {str(e)}")
    
    def get_realistic_calculation_data(self) -> Dict[str, Any]:
        """Generate realistic EV charging station calculation data"""
        return {
            "name": "Downtown EV Hub - Financial District",
            "equipment_costs": {
                "level2_chargers": {
                    "quantity": 4,
                    "unit_cost": 3000
                },
                "level3_chargers": {
                    "quantity": 2,
                    "unit_cost": 50000
                },
                "transformer": 25000,
                "electrical_infrastructure": 15000,
                "networking_software": 8000
            },
            "installation_costs": {
                "site_preparation": 12000,
                "electrical_installation": 18000,
                "permits": 3500,
                "labor_costs": 15000
            },
            "operating_costs": {
                "electricity_cost_per_kwh": 0.12,
                "maintenance": 5000,
                "network_fees": 2400,
                "insurance": 1200,
                "land_lease": 6000
            },
            "pricing_strategy": {
                "level2_rate": 0.25,
                "level3_rate": 0.45,
                "membership_fee": 9.99
            },
            "usage_projections": {
                "daily_sessions_level2": 20,
                "daily_sessions_level3": 10,
                "avg_session_duration": 2.5,
                "avg_energy_per_session": 25,
                "growth_rate": 10
            },
            "timeline": {
                "analysis_years": 5
            },
            "base_currency": "USD",
            "location": "Downtown Financial District, San Francisco, CA"
        }
    
    def test_create_calculation(self):
        """Test POST /api/calculations - Create new calculation"""
        try:
            calculation_data = self.get_realistic_calculation_data()
            
            response = self.session.post(
                f"{self.base_url}/calculations",
                json=calculation_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ["id", "name", "created_at", "results"]
                
                if all(field in data for field in required_fields):
                    self.created_calculation_id = data["id"]
                    results = data["results"]
                    
                    # Validate calculation results
                    result_fields = ["total_investment", "roi", "payback_period", "annual_revenue", "annual_profit"]
                    if all(field in results for field in result_fields):
                        roi = results["roi"]
                        payback = results["payback_period"]
                        investment = results["total_investment"]
                        
                        self.log_test("Create Calculation", True, 
                                    f"Created calculation with ROI: {roi}%, Payback: {payback} years, Investment: ${investment:,.2f}", 
                                    data)
                    else:
                        self.log_test("Create Calculation", False, "Results missing required calculation fields", data)
                else:
                    self.log_test("Create Calculation", False, "Response missing required fields", data)
            else:
                self.log_test("Create Calculation", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test("Create Calculation", False, f"Request failed: {str(e)}")
    
    def test_get_calculation(self):
        """Test GET /api/calculations/{id} - Get specific calculation"""
        if not self.created_calculation_id:
            self.log_test("Get Calculation", False, "No calculation ID available (create test may have failed)")
            return
            
        try:
            response = self.session.get(f"{self.base_url}/calculations/{self.created_calculation_id}")
            
            if response.status_code == 200:
                data = response.json()
                if data["id"] == self.created_calculation_id:
                    self.log_test("Get Calculation", True, f"Retrieved calculation: {data['name']}", data)
                else:
                    self.log_test("Get Calculation", False, "Retrieved calculation has wrong ID", data)
            elif response.status_code == 404:
                self.log_test("Get Calculation", False, "Calculation not found (404)")
            else:
                self.log_test("Get Calculation", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test("Get Calculation", False, f"Request failed: {str(e)}")
    
    def test_update_calculation(self):
        """Test PUT /api/calculations/{id} - Update calculation"""
        if not self.created_calculation_id:
            self.log_test("Update Calculation", False, "No calculation ID available (create test may have failed)")
            return
            
        try:
            # Modify the calculation data
            updated_data = self.get_realistic_calculation_data()
            updated_data["name"] = "Updated Downtown EV Hub - Premium Location"
            updated_data["usage_projections"]["growth_rate"] = 15  # Increase growth rate
            
            response = self.session.put(
                f"{self.base_url}/calculations/{self.created_calculation_id}",
                json=updated_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data["name"] == updated_data["name"]:
                    self.log_test("Update Calculation", True, f"Updated calculation: {data['name']}", data)
                else:
                    self.log_test("Update Calculation", False, "Calculation not properly updated", data)
            elif response.status_code == 404:
                self.log_test("Update Calculation", False, "Calculation not found (404)")
            else:
                self.log_test("Update Calculation", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test("Update Calculation", False, f"Request failed: {str(e)}")
    
    def test_list_calculations(self):
        """Test GET /api/calculations - List all calculations"""
        try:
            response = self.session.get(f"{self.base_url}/calculations")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    if len(data) > 0:
                        # Check if summary objects have required fields
                        first_calc = data[0]
                        required_fields = ["id", "name", "roi", "total_investment", "payback_period"]
                        if all(field in first_calc for field in required_fields):
                            self.log_test("List Calculations", True, f"Retrieved {len(data)} calculations", data)
                        else:
                            self.log_test("List Calculations", False, "Summary objects missing required fields", data)
                    else:
                        self.log_test("List Calculations", True, "Retrieved empty calculation list (valid)", data)
                else:
                    self.log_test("List Calculations", False, "Response is not a list", data)
            else:
                self.log_test("List Calculations", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test("List Calculations", False, f"Request failed: {str(e)}")
    
    def test_delete_calculation(self):
        """Test DELETE /api/calculations/{id} - Delete calculation"""
        if not self.created_calculation_id:
            self.log_test("Delete Calculation", False, "No calculation ID available (create test may have failed)")
            return
            
        try:
            response = self.session.delete(f"{self.base_url}/calculations/{self.created_calculation_id}")
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    self.log_test("Delete Calculation", True, f"Deleted calculation: {data['message']}", data)
                    
                    # Verify deletion by trying to get the calculation
                    verify_response = self.session.get(f"{self.base_url}/calculations/{self.created_calculation_id}")
                    if verify_response.status_code == 404:
                        self.log_test("Delete Verification", True, "Calculation properly deleted (404 on get)")
                    else:
                        self.log_test("Delete Verification", False, "Calculation still exists after deletion")
                else:
                    self.log_test("Delete Calculation", False, "Response missing message field", data)
            elif response.status_code == 404:
                self.log_test("Delete Calculation", False, "Calculation not found (404)")
            else:
                self.log_test("Delete Calculation", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_test("Delete Calculation", False, f"Request failed: {str(e)}")
    
    def test_validation_errors(self):
        """Test validation with invalid data"""
        try:
            # Test with negative values
            invalid_data = self.get_realistic_calculation_data()
            invalid_data["equipment_costs"]["level2_chargers"]["unit_cost"] = -1000  # Negative cost
            
            response = self.session.post(
                f"{self.base_url}/calculations",
                json=invalid_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 400:
                self.log_test("Validation - Negative Values", True, "Properly rejected negative values")
            else:
                self.log_test("Validation - Negative Values", False, f"Should have returned 400, got {response.status_code}")
                
        except Exception as e:
            self.log_test("Validation - Negative Values", False, f"Request failed: {str(e)}")
        
        try:
            # Test with unrealistic usage
            invalid_data = self.get_realistic_calculation_data()
            invalid_data["usage_projections"]["daily_sessions_level2"] = 1000  # Unrealistic sessions
            
            response = self.session.post(
                f"{self.base_url}/calculations",
                json=invalid_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 400:
                self.log_test("Validation - Unrealistic Usage", True, "Properly rejected unrealistic usage")
            else:
                self.log_test("Validation - Unrealistic Usage", False, f"Should have returned 400, got {response.status_code}")
                
        except Exception as e:
            self.log_test("Validation - Unrealistic Usage", False, f"Request failed: {str(e)}")
    
    def test_404_errors(self):
        """Test 404 error handling"""
        try:
            # Test getting non-existent calculation
            fake_id = "non-existent-calculation-id"
            response = self.session.get(f"{self.base_url}/calculations/{fake_id}")
            
            if response.status_code == 404:
                self.log_test("404 Handling - Get", True, "Properly returned 404 for non-existent calculation")
            else:
                self.log_test("404 Handling - Get", False, f"Should have returned 404, got {response.status_code}")
                
        except Exception as e:
            self.log_test("404 Handling - Get", False, f"Request failed: {str(e)}")
        
        try:
            # Test updating non-existent calculation
            fake_id = "non-existent-calculation-id"
            update_data = self.get_realistic_calculation_data()
            
            response = self.session.put(
                f"{self.base_url}/calculations/{fake_id}",
                json=update_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 404:
                self.log_test("404 Handling - Update", True, "Properly returned 404 for non-existent calculation")
            else:
                self.log_test("404 Handling - Update", False, f"Should have returned 404, got {response.status_code}")
                
        except Exception as e:
            self.log_test("404 Handling - Update", False, f"Request failed: {str(e)}")
    
    def run_all_tests(self):
        """Run all test scenarios"""
        print(f"🚀 Starting EV Charging Station ROI Calculator API Tests")
        print(f"📍 Testing against: {self.base_url}")
        print("=" * 80)
        
        # Core functionality tests
        self.test_health_check()
        self.test_exchange_rates()
        self.test_currencies()
        
        # CRUD operations
        self.test_create_calculation()
        self.test_get_calculation()
        self.test_list_calculations()
        self.test_update_calculation()
        self.test_delete_calculation()
        
        # Error handling tests
        self.test_validation_errors()
        self.test_404_errors()
        
        # Summary
        print("=" * 80)
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"📊 TEST SUMMARY")
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  • {result['test']}: {result['details']}")
        
        print("=" * 80)

if __name__ == "__main__":
    tester = EVChargingAPITester()
    tester.run_all_tests()