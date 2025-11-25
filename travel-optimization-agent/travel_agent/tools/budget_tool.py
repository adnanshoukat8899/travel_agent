from typing import Dict, List, Any, Tuple
import math

class BudgetTool:
    """Tool for budget optimization and allocation across multiple destinations"""
    
    def __init__(self):
        self.cost_indices = self._initialize_cost_indices()
    
    def _initialize_cost_indices(self) -> Dict[str, float]:
        """Initialize cost of living indices for different destinations"""
        return {
            "paris": 1.3,      # High cost
            "london": 1.4,     # High cost
            "tokyo": 1.4,      # High cost
            "rome": 1.1,       # Medium-high cost
            "new york": 1.5,   # Very high cost
            "barcelona": 1.0,  # Medium cost
            "berlin": 0.9,     # Medium cost
            "amsterdam": 1.2,  # High cost
            "bangkok": 0.7,    # Low cost
            "bali": 0.8,       # Low cost
            "dubai": 1.3,      # High cost
            "singapore": 1.3,  # High cost
            "sydney": 1.2,     # High cost
            "istanbul": 0.8,   # Low-medium cost
            "prague": 0.9,     # Medium cost
            "vienna": 1.1,     # Medium-high cost
            "default": 1.0     # Default medium cost
        }
    
    def optimize_budget_allocation(self, destinations: List[str], total_budget: float, 
                                 travel_dates: Dict[str, str], preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Optimize budget allocation across multiple destinations
        
        Args:
            destinations: List of destination names
            total_budget: Total available budget
            travel_dates: Dictionary of dates for each destination
            preferences: User preferences (travel_style, accommodation, etc.)
            
        Returns:
            Dictionary with optimized budget allocation
        """
        if not destinations:
            return {"error": "No destinations provided"}
        
        travel_style = preferences.get("travel_style", "moderate") if preferences else "moderate"
        
        # Calculate base allocation
        num_destinations = len(destinations)
        base_allocation = total_budget / num_destinations
        
        # Apply cost indices and travel style adjustments
        allocations = {}
        weighted_sum = 0
        
        for destination in destinations:
            dest_key = self._get_destination_key(destination)
            cost_index = self.cost_indices.get(dest_key, self.cost_indices["default"])
            
            # Adjust for travel style
            style_multiplier = self._get_travel_style_multiplier(travel_style)
            adjusted_allocation = base_allocation * cost_index * style_multiplier
            
            allocations[destination] = {
                "base_allocation": round(adjusted_allocation, 2),
                "cost_index": cost_index,
                "travel_style_multiplier": style_multiplier
            }
            weighted_sum += cost_index * style_multiplier
        
        # Normalize allocations to match total budget
        normalized_allocations = {}
        for destination, allocation_data in allocations.items():
            normalized_amount = (allocation_data["base_allocation"] / weighted_sum) * total_budget
            normalized_allocations[destination] = round(normalized_amount, 2)
        
        # Calculate category breakdowns
        category_breakdown = self._calculate_category_breakdown(normalized_allocations, preferences)
        
        # Generate recommendations
        recommendations = self._generate_budget_recommendations(normalized_allocations, preferences)
        
        return {
            "total_budget": total_budget,
            "allocations": normalized_allocations,
            "category_breakdown": category_breakdown,
            "recommendations": recommendations,
            "remaining_budget": self._calculate_remaining_budget(total_budget, normalized_allocations, category_breakdown),
            "efficiency_score": self._calculate_budget_efficiency(normalized_allocations, preferences)
        }
    
    def _get_destination_key(self, destination: str) -> str:
        """Extract destination key from full location string"""
        return destination.lower().split(",")[0].strip()
    
    def _get_travel_style_multiplier(self, travel_style: str) -> float:
        """Get budget multiplier based on travel style"""
        multipliers = {
            "budget": 0.7,
            "moderate": 1.0,
            "luxury": 1.5,
            "backpacker": 0.5
        }
        return multipliers.get(travel_style.lower(), 1.0)
    
    def _calculate_category_breakdown(self, allocations: Dict[str, float], 
                                   preferences: Dict[str, Any] = None) -> Dict[str, Dict[str, float]]:
        """Calculate budget breakdown by category for each destination"""
        category_breakdown = {}
        accommodation_pref = preferences.get("accommodation", "hotel") if preferences else "hotel"
        
        for destination, allocation in allocations.items():
            # Define category percentages based on travel style and preferences
            if accommodation_pref == "luxury":
                categories = {
                    "accommodation": 0.4,
                    "food": 0.25,
                    "activities": 0.2,
                    "transport": 0.1,
                    "miscellaneous": 0.05
                }
            elif accommodation_pref == "hostel":
                categories = {
                    "accommodation": 0.2,
                    "food": 0.3,
                    "activities": 0.3,
                    "transport": 0.15,
                    "miscellaneous": 0.05
                }
            else:  # hotel (moderate)
                categories = {
                    "accommodation": 0.3,
                    "food": 0.3,
                    "activities": 0.25,
                    "transport": 0.1,
                    "miscellaneous": 0.05
                }
            
            destination_breakdown = {}
            for category, percentage in categories.items():
                destination_breakdown[category] = round(allocation * percentage, 2)
            
            category_breakdown[destination] = destination_breakdown
        
        return category_breakdown
    
    def _calculate_remaining_budget(self, total_budget: float, allocations: Dict[str, float],
                                  category_breakdown: Dict[str, Dict[str, float]]) -> float:
        """Calculate remaining budget after allocations"""
        total_allocated = sum(allocations.values())
        return round(total_budget - total_allocated, 2)
    
    def _calculate_budget_efficiency(self, allocations: Dict[str, float], 
                                  preferences: Dict[str, Any] = None) -> float:
        """Calculate budget efficiency score (0-100)"""
        # Simple efficiency calculation based on allocation balance
        if len(allocations) <= 1:
            return 100.0
        
        values = list(allocations.values())
        avg_allocation = sum(values) / len(values)
        
        # Calculate coefficient of variation (lower is better)
        variance = sum((x - avg_allocation) ** 2 for x in values) / len(values)
        std_dev = math.sqrt(variance)
        cv = std_dev / avg_allocation if avg_allocation > 0 else 0
        
        # Convert to efficiency score (0-100)
        efficiency = max(0, 100 - (cv * 100))
        return round(efficiency, 1)
    
    def _generate_budget_recommendations(self, allocations: Dict[str, float], 
                                       preferences: Dict[str, Any] = None) -> List[str]:
        """Generate budget optimization recommendations"""
        recommendations = []
        
        if len(allocations) > 1:
            values = list(allocations.values())
            avg_allocation = sum(values) / len(values)
            max_allocation = max(values)
            min_allocation = min(values)
            
            # Identify significantly over-allocated destinations
            for destination, allocation in allocations.items():
                if allocation > avg_allocation * 1.3:
                    recommendations.append(
                        f"Consider reducing stay in {destination} or finding budget accommodations"
                    )
                elif allocation < avg_allocation * 0.7:
                    recommendations.append(
                        f"Consider extending stay in {destination} for better value"
                    )
        
        # Travel style specific recommendations
        travel_style = preferences.get("travel_style", "moderate") if preferences else "moderate"
        if travel_style == "luxury":
            recommendations.append("Consider moderate accommodations to free up budget for experiences")
        elif travel_style == "budget":
            recommendations.append("Look for free walking tours and local eateries to stretch your budget")
        
        # General recommendations
        recommendations.extend([
            "Book flights and accommodations in advance for better prices",
            "Consider travel insurance for unexpected expenses",
            "Set aside 10% of budget for emergency funds"
        ])
        
        return recommendations
    
    def calculate_daily_budget(self, destination: str, total_allocation: float, 
                             days: int, preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Calculate daily budget breakdown for a specific destination
        
        Args:
            destination: Destination name
            total_allocation: Total budget allocated for this destination
            days: Number of days at destination
            preferences: User preferences
            
        Returns:
            Dictionary with daily budget breakdown
        """
        if days <= 0:
            return {"error": "Number of days must be positive"}
        
        daily_total = total_allocation / days
        
        # Get category percentages
        accommodation_pref = preferences.get("accommodation", "hotel") if preferences else "hotel"
        if accommodation_pref == "luxury":
            categories = {"accommodation": 120, "food": 60, "activities": 50, "transport": 20, "misc": 10}
        elif accommodation_pref == "hostel":
            categories = {"accommodation": 30, "food": 40, "activities": 40, "transport": 15, "misc": 5}
        else:  # hotel
            categories = {"accommodation": 80, "food": 50, "activities": 40, "transport": 15, "misc": 5}
        
        # Adjust to match daily total
        total_suggested = sum(categories.values())
        scale_factor = daily_total / total_suggested
        
        daily_breakdown = {}
        for category, amount in categories.items():
            daily_breakdown[category] = round(amount * scale_factor, 2)
        
        return {
            "destination": destination,
            "days": days,
            "daily_total": round(daily_total, 2),
            "daily_breakdown": daily_breakdown,
            "total_allocation": total_allocation,
            "suggested_activities": self._suggest_daily_activities(destination, daily_breakdown["activities"])
        }
    
    def _suggest_daily_activities(self, destination: str, activity_budget: float) -> List[str]:
        """Suggest activities based on daily activity budget"""
        suggestions = []
        
        if activity_budget > 75:
            suggestions.extend([
                "Guided tours and experiences",
                "Museum and attraction entries",
                "Adventure activities",
                "Cultural performances"
            ])
        elif activity_budget > 40:
            suggestions.extend([
                "Museum entries",
                "Local tours",
                "Entry to major attractions"
            ])
        else:
            suggestions.extend([
                "Free walking tours",
                "Public parks and gardens",
                "Window shopping",
                "Self-guided exploration"
            ])
        
        return suggestions
    
    def compare_budget_scenarios(self, destinations: List[str], total_budget: float,
                               scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Compare different budget allocation scenarios
        
        Args:
            destinations: List of destinations
            total_budget: Total available budget
            scenarios: List of scenario configurations
            
        Returns:
            Dictionary with scenario comparisons
        """
        comparison = {}
        
        for i, scenario in enumerate(scenarios, 1):
            preferences = scenario.get("preferences", {})
            allocation_result = self.optimize_budget_allocation(
                destinations, total_budget, {}, preferences
            )
            
            comparison[f"scenario_{i}"] = {
                "preferences": preferences,
                "allocations": allocation_result["allocations"],
                "efficiency_score": allocation_result["efficiency_score"],
                "recommendations": allocation_result["recommendations"][:3]  # Top 3
            }
        
        return {
            "total_budget": total_budget,
            "destinations": destinations,
            "scenario_comparison": comparison,
            "best_scenario": self._identify_best_scenario(comparison)
        }
    
    def _identify_best_scenario(self, comparison: Dict[str, Any]) -> str:
        """Identify the best scenario based on efficiency score"""
        best_scenario = None
        best_score = -1
        
        for scenario_name, scenario_data in comparison.items():
            if scenario_data["efficiency_score"] > best_score:
                best_score = scenario_data["efficiency_score"]
                best_scenario = scenario_name
        
        return best_scenario