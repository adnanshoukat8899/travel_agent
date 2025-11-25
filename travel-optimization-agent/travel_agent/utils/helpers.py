import json
import re
from typing import Dict, List, Any
from datetime import datetime, timedelta

class TravelHelpers:
    """Helper functions for travel planning and data processing"""
    
    @staticmethod
    def validate_travel_dates(start_date: str, end_date: str) -> Dict[str, Any]:
        """
        Validate travel dates and calculate trip duration
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Dictionary with validation results and duration
        """
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            
            if end < start:
                return {
                    "valid": False,
                    "error": "End date cannot be before start date"
                }
            
            duration_days = (end - start).days + 1  # Inclusive of both dates
            
            return {
                "valid": True,
                "start_date": start_date,
                "end_date": end_date,
                "duration_days": duration_days,
                "season": TravelHelpers._get_season(start),
                "weekend_days": TravelHelpers._count_weekends(start, end)
            }
            
        except ValueError as e:
            return {
                "valid": False,
                "error": f"Invalid date format: {str(e)}. Use YYYY-MM-DD format."
            }
    
    @staticmethod
    def _get_season(date: datetime) -> str:
        """Get season based on date"""
        month = date.month
        if month in [12, 1, 2]:
            return "winter"
        elif month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        else:
            return "fall"
    
    @staticmethod
    def _count_weekends(start: datetime, end: datetime) -> int:
        """Count weekend days (Saturday and Sunday) in the date range"""
        weekend_days = 0
        current = start
        
        while current <= end:
            if current.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
                weekend_days += 1
            current += timedelta(days=1)
        
        return weekend_days
    
    @staticmethod
    def calculate_packing_score(itinerary: Dict[str, Any], preferences: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate packing efficiency score based on itinerary and preferences
        
        Args:
            itinerary: Travel itinerary
            preferences: User preferences
            
        Returns:
            Dictionary with packing analysis
        """
        score = 100  # Start with perfect score
        
        deductions = []
        
        # Check for activity variety
        activities = TravelHelpers._extract_activities(itinerary)
        activity_types = set()
        
        for activity in activities:
            if "type" in activity:
                activity_types.add(activity["type"])
        
        # Deduct for too many activity types requiring different gear
        if len(activity_types) > 3:
            deduction = (len(activity_types) - 3) * 5
            score -= deduction
            deductions.append(f"Multiple activity types require different gear: -{deduction}")
        
        # Check for climate variations
        climates = TravelHelpers._detect_climate_variations(itinerary)
        if len(climates) > 1:
            deduction = (len(climates) - 1) * 10
            score -= deduction
            deductions.append(f"Multiple climate zones require versatile packing: -{deduction}")
        
        # Check for formal events
        if TravelHelpers._has_formal_events(itinerary):
            score -= 5
            deductions.append("Formal events require additional clothing: -5")
        
        # Apply travel style modifier
        travel_style = preferences.get("travel_style", "moderate")
        if travel_style == "luxury":
            score -= 10  # Luxury travelers typically pack more
            deductions.append("Luxury travel style typically requires more items: -10")
        elif travel_style == "budget":
            score += 5   # Budget travelers typically pack less
            deductions.append("Budget travel style encourages minimal packing: +5")
        
        return {
            "packing_score": max(0, min(100, score)),
            "efficiency_level": TravelHelpers._get_efficiency_level(score),
            "deductions": deductions,
            "activity_types": list(activity_types),
            "recommended_luggage": TravelHelpers._recommend_luggage_type(score, len(activities))
        }
    
    @staticmethod
    def _extract_activities(itinerary: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract all activities from itinerary"""
        activities = []
        
        if "itinerary" in itinerary:
            for day in itinerary["itinerary"]:
                for time_slot in ["morning", "afternoon", "evening"]:
                    if time_slot in day and isinstance(day[time_slot], dict):
                        activities.append(day[time_slot])
        
        return activities
    
    @staticmethod
    def _detect_climate_variations(itinerary: Dict[str, Any]) -> List[str]:
        """Detect different climate conditions in itinerary"""
        climates = set()
        
        # This is a simplified version - in reality, you'd check actual weather data
        if "destination" in itinerary:
            dest = itinerary["destination"].lower()
            if any(word in dest for word in ["beach", "tropical"]):
                climates.add("tropical")
            if any(word in dest for word in ["mountain", "alps"]):
                climates.add("mountain")
            if any(word in dest for word in ["city", "urban"]):
                climates.add("urban")
        
        return list(climates)
    
    @staticmethod
    def _has_formal_events(itinerary: Dict[str, Any]) -> bool:
        """Check if itinerary includes formal events"""
        formal_keywords = ["fine dining", "theater", "opera", "gala", "formal", "luxury"]
        
        activities = TravelHelpers._extract_activities(itinerary)
        for activity in activities:
            activity_desc = str(activity).lower()
            if any(keyword in activity_desc for keyword in formal_keywords):
                return True
        
        return False
    
    @staticmethod
    def _get_efficiency_level(score: int) -> str:
        """Get packing efficiency level based on score"""
        if score >= 90:
            return "excellent"
        elif score >= 75:
            return "good"
        elif score >= 60:
            return "average"
        else:
            return "needs_improvement"
    
    @staticmethod
    def _recommend_luggage_type(score: int, activity_count: int) -> str:
        """Recommend luggage type based on packing score and activities"""
        if activity_count <= 5 and score >= 80:
            return "carry_on"
        elif activity_count <= 10 and score >= 70:
            return "medium_checkin"
        else:
            return "large_checkin"
    
    @staticmethod
    def generate_travel_checklist(duration_days: int, travel_style: str, 
                                has_international: bool = False) -> Dict[str, List[str]]:
        """
        Generate comprehensive travel checklist
        
        Args:
            duration_days: Trip duration
            travel_style: Travel style (budget, moderate, luxury)
            has_international: Whether travel is international
            
        Returns:
            Dictionary with categorized checklist items
        """
        checklist = {
            "documents": [
                "Passport" if has_international else "Government ID",
                "Travel insurance documents",
                "Booking confirmations",
                "Credit/debit cards",
                "Emergency contact information"
            ],
            "electronics": [
                "Phone and charger",
                "Power bank",
                "Universal adapter" if has_international else "Charging cables",
                "Headphones"
            ],
            "clothing": TravelHelpers._get_clothing_items(duration_days, travel_style),
            "toiletries": [
                "Toothbrush and toothpaste",
                "Deodorant",
                "Shampoo and conditioner",
                "Basic first aid kit"
            ],
            "miscellaneous": [
                "Reusable water bottle",
                "Snacks",
                "Book or entertainment",
                "Travel pillow for long flights"
            ]
        }
        
        # Add international-specific items
        if has_international:
            checklist["documents"].extend([
                "Visa documents",
                "Vaccination records if required",
                "International driving permit if needed"
            ])
            checklist["miscellaneous"].append("Language translation app or phrasebook")
        
        return checklist
    
    @staticmethod
    def _get_clothing_items(duration_days: int, travel_style: str) -> List[str]:
        """Get clothing items based on trip duration and travel style"""
        base_items = [
            f"{duration_days + 2} pairs of underwear",
            f"{duration_days + 2} pairs of socks",
            f"{min(5, duration_days)} shirts/tops",
            f"{min(3, duration_days // 2)} pants/bottoms",
            "1-2 sweaters/jackets",
            "Comfortable walking shoes",
            "Sleepwear"
        ]
        
        if travel_style == "luxury":
            base_items.extend([
                "Formal attire",
                "Dress shoes",
                "Accessories"
            ])
        elif travel_style == "budget":
            base_items.extend([
                "Quick-dry clothing",
                "Multi-purpose items"
            ])
        
        return base_items
    
    @staticmethod
    def calculate_carbon_footprint(itinerary: Dict[str, Any], 
                                 transport_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate estimated carbon footprint for the trip
        
        Args:
            itinerary: Travel itinerary
            transport_data: Transportation data with distances and modes
            
        Returns:
            Dictionary with carbon footprint analysis
        """
        # Carbon emission factors (kg CO2 per passenger km)
        emission_factors = {
            "flight": 0.255,
            "train": 0.041,
            "bus": 0.105,
            "car": 0.192
        }
        
        total_emissions = 0
        transport_breakdown = {}
        
        # Calculate emissions from transportation
        if "routes" in transport_data:
            for route_key, route in transport_data["routes"].items():
                distance = route.get("distance_km", 0)
                transport_mode = route.get("recommended_transport", "flight")
                emission_factor = emission_factors.get(transport_mode, 0.2)
                
                route_emissions = distance * emission_factor
                total_emissions += route_emissions
                
                transport_breakdown[route_key] = {
                    "distance_km": distance,
                    "transport_mode": transport_mode,
                    "emissions_kg": round(route_emissions, 2)
                }
        
        # Calculate accommodation emissions (simplified)
        if "itinerary" in itinerary:
            accommodation_days = len(itinerary["itinerary"])
            # Average hotel emissions: 15 kg CO2 per night
            accommodation_emissions = accommodation_days * 15
            total_emissions += accommodation_emissions
        
        # Calculate offset suggestions
        offset_suggestions = TravelHelpers._generate_offset_suggestions(total_emissions)
        
        return {
            "total_emissions_kg": round(total_emissions, 2),
            "transport_breakdown": transport_breakdown,
            "accommodation_emissions_kg": round(accommodation_emissions, 2) if 'accommodation_emissions' in locals() else 0,
            "carbon_rating": TravelHelpers._get_carbon_rating(total_emissions),
            "offset_suggestions": offset_suggestions,
            "equivalent_trees": round(total_emissions / 21.77, 1)  # Average tree absorbs 21.77 kg CO2 per year
        }
    
    @staticmethod
    def _get_carbon_rating(total_emissions: float) -> str:
        """Get carbon footprint rating"""
        if total_emissions < 100:
            return "very_low"
        elif total_emissions < 500:
            return "low"
        elif total_emissions < 1000:
            return "moderate"
        elif total_emissions < 2000:
            return "high"
        else:
            return "very_high"
    
    @staticmethod
    def _generate_offset_suggestions(total_emissions: float) -> List[str]:
        """Generate carbon offset suggestions"""
        suggestions = []
        
        if total_emissions > 500:
            suggestions.append("Consider carbon offset programs for your flights")
        
        if total_emissions > 1000:
            suggestions.extend([
                "Choose direct flights when possible to reduce takeoff/landing emissions",
                "Use public transportation at destinations",
                "Select eco-friendly accommodations"
            ])
        
        suggestions.extend([
            "Pack light to reduce transportation emissions",
            "Choose trains over flights for shorter distances",
            "Support local and sustainable businesses"
        ])
        
        return suggestions
    
    @staticmethod
    def format_itinerary_for_display(itinerary: Dict[str, Any]) -> str:
        """
        Format itinerary into human-readable string
        
        Args:
            itinerary: Travel itinerary data
            
        Returns:
            Formatted string representation
        """
        if "error" in itinerary:
            return f"Error: {itinerary['error']}"
        
        lines = []
        
        # Header
        lines.append(f"🌍 {itinerary.get('destination', 'Unknown Destination')}")
        lines.append(f"📅 {itinerary.get('duration', 'N/A')}")
        lines.append(f"💰 Budget Level: {itinerary.get('budget_level', 'N/A')}")
        lines.append("=" * 50)
        
        # Daily itinerary
        if "itinerary" in itinerary:
            for day in itinerary["itinerary"]:
                lines.append(f"\n📅 Day {day.get('day', 'N/A')}: {day.get('theme', '')}")
                lines.append("-" * 30)
                
                for time_slot in ["morning", "afternoon", "evening"]:
                    if time_slot in day and isinstance(day[time_slot], dict):
                        activity = day[time_slot]
                        cost = activity.get('cost', 0)
                        lines.append(f"🕒 {time_slot.title()}: {activity.get('activity', 'N/A')}")
                        lines.append(f"   💰 ${cost} | ⏱️ {activity.get('duration_hours', '?')}h")
                        if activity.get('location'):
                            lines.append(f"   📍 {activity['location']}")
                        if activity.get('notes'):
                            lines.append(f"   💡 {activity['notes']}")
                
                if "total_daily_cost" in day:
                    lines.append(f"💰 Daily Total: ${day['total_daily_cost']}")
        
        # Additional sections
        sections = [
            ("accommodation_recommendations", "🏨 Accommodation"),
            ("food_recommendations", "🍽️ Food Recommendations"),
            ("transportation_tips", "🚗 Transportation Tips"),
            ("travel_tips", "💡 Travel Tips")
        ]
        
        for key, title in sections:
            if key in itinerary and itinerary[key]:
                lines.append(f"\n{title}:")
                for item in itinerary[key]:
                    if isinstance(item, dict):
                        lines.append(f"  • {item.get('name', str(item))}")
                    else:
                        lines.append(f"  • {item}")
        
        return "\n".join(lines)
    
    @staticmethod
    def create_travel_summary(itinerary: Dict[str, Any], budget_data: Dict[str, Any],
                            transport_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create comprehensive travel summary
        
        Args:
            itinerary: Travel itinerary
            budget_data: Budget allocation data
            transport_data: Transportation data
            
        Returns:
            Comprehensive travel summary
        """
        summary = {
            "trip_overview": {
                "destinations": itinerary.get("destination", "Multiple destinations"),
                "duration": itinerary.get("duration", "N/A"),
                "total_estimated_cost": itinerary.get("total_cost_estimate", 0)
            },
            "budget_summary": {
                "total_budget": budget_data.get("total_budget", 0),
                "allocated_budget": sum(budget_data.get("allocations", {}).values()),
                "remaining_budget": budget_data.get("remaining_budget", 0),
                "efficiency_score": budget_data.get("efficiency_score", 0)
            },
            "transport_summary": {
                "total_travel_cost": transport_data.get("total_travel_cost", 0),
                "total_travel_time_hours": transport_data.get("total_travel_time", 0),
                "transport_modes_used": list(set(
                    route.get("recommended_transport", "unknown") 
                    for route in transport_data.get("routes", {}).values()
                ))
            },
            "key_recommendations": budget_data.get("recommendations", [])[:3]  # Top 3
        }
        
        # Add packing score if available
        if "packing_suggestions" in itinerary:
            summary["packing_info"] = {
                "suggestions": itinerary["packing_suggestions"][:5],  # Top 5
                "estimated_luggage": "carry_on"  # Simplified
            }
        
        return summary