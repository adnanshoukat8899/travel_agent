import google.generativeai as genai
import os
import json
import re
from typing import Dict, List, Any
from dotenv import load_dotenv

load_dotenv()

class AIItineraryTool:
    """Tool for generating detailed itineraries using Gemini AI"""
    
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-001')
        
        # System prompts for different types of itineraries
        self.system_prompts = {
            "standard": """You are an expert travel itinerary planner. Create detailed, practical, and enjoyable travel itineraries based on user preferences.
            
            RESPONSE FORMAT (JSON):
            {
                "destination": "City, Country",
                "duration": "X days",
                "budget_level": "budget/moderate/luxury",
                "total_cost_estimate": 0,
                "itinerary": [
                    {
                        "day": 1,
                        "date": "YYYY-MM-DD",
                        "theme": "Theme for the day",
                        "morning": {
                            "activity": "Activity description",
                            "duration_hours": 2.5,
                            "cost": 25.0,
                            "location": "Specific location",
                            "notes": "Helpful tips"
                        },
                        "afternoon": {
                            "activity": "Activity description", 
                            "duration_hours": 3.0,
                            "cost": 40.0,
                            "location": "Specific location",
                            "notes": "Helpful tips"
                        },
                        "evening": {
                            "activity": "Activity description",
                            "duration_hours": 2.0,
                            "cost": 60.0,
                            "location": "Specific location",
                            "notes": "Helpful tips"
                        },
                        "total_daily_cost": 125.0
                    }
                ],
                "accommodation_recommendations": [
                    {
                        "type": "hotel/hostel/vacation_rental",
                        "name": "Place name",
                        "price_per_night": 120.0,
                        "location": "Neighborhood",
                        "pros": ["List of advantages"],
                        "cons": ["List of disadvantages"]
                    }
                ],
                "transportation_tips": ["Tip 1", "Tip 2"],
                "food_recommendations": [
                    {
                        "meal_type": "breakfast/lunch/dinner",
                        "restaurant": "Restaurant name",
                        "cuisine": "Type of cuisine",
                        "price_range": "$/$$/$$$",
                        "must_try": ["Dish 1", "Dish 2"]
                    }
                ],
                "travel_tips": ["General tip 1", "General tip 2"],
                "emergency_info": {
                    "emergency_number": "Local emergency number",
                    "hospital": "Nearest hospital info",
                    "embassy": "Embassy contact if applicable"
                }
            }""",
            
            "budget": """You are a budget travel expert. Create cost-effective itineraries that maximize value while minimizing expenses.
            Focus on free activities, budget accommodations, and local experiences.""",
            
            "luxury": """You are a luxury travel concierge. Create premium itineraries with high-end experiences, luxury accommodations, and exclusive activities.""",
            
            "family": """You are a family travel specialist. Create family-friendly itineraries with activities suitable for children, 
            considering nap times, easy transportation, and child-friendly dining.""",
            
            "adventure": """You are an adventure travel guide. Create active itineraries with outdoor activities, adventure sports, 
            and immersive cultural experiences."""
        }
    
    def generate_itinerary(self, destinations: List[str], duration_days: int, budget: float,
                         preferences: Dict[str, Any] = None, itinerary_type: str = "standard") -> Dict[str, Any]:
        """
        Generate a detailed travel itinerary using AI
        
        Args:
            destinations: List of destination names
            duration_days: Total trip duration in days
            budget: Total trip budget
            preferences: User preferences and constraints
            itinerary_type: Type of itinerary (standard, budget, luxury, family, adventure)
            
        Returns:
            Dictionary with detailed itinerary
        """
        try:
            # Build the prompt
            prompt = self._build_itinerary_prompt(destinations, duration_days, budget, preferences, itinerary_type)
            
            # Generate response
            response = self.model.generate_content(prompt)
            
            # Parse and clean the response
            itinerary_data = self._parse_ai_response(response.text)
            
            # Enhance with additional calculations
            enhanced_itinerary = self._enhance_itinerary_data(itinerary_data, budget, preferences)
            
            return {
                "success": True,
                "itinerary": enhanced_itinerary,
                "raw_response": response.text,
                "prompt_used": prompt
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "itinerary": None
            }
    
    def _build_itinerary_prompt(self, destinations: List[str], duration_days: int, budget: float,
                              preferences: Dict[str, Any], itinerary_type: str) -> str:
        """Build the prompt for AI itinerary generation"""
        
        system_prompt = self.system_prompts.get(itinerary_type, self.system_prompts["standard"])
        
        user_prompt = f"""
        Create a {duration_days}-day travel itinerary with the following details:
        
        DESTINATIONS: {', '.join(destinations)}
        TOTAL BUDGET: ${budget:,.2f}
        TRIP TYPE: {itinerary_type.upper()}
        """
        
        if preferences:
            user_prompt += "\nPREFERENCES:\n"
            if preferences.get("interests"):
                user_prompt += f"Interests: {', '.join(preferences['interests'])}\n"
            if preferences.get("travel_style"):
                user_prompt += f"Travel Style: {preferences['travel_style']}\n"
            if preferences.get("accommodation"):
                user_prompt += f"Accommodation Preference: {preferences['accommodation']}\n"
            if preferences.get("food_preferences"):
                user_prompt += f"Food Preferences: {preferences['food_preferences']}\n"
            if preferences.get("physical_activity_level"):
                user_prompt += f"Activity Level: {preferences['physical_activity_level']}\n"
            if preferences.get("special_requirements"):
                user_prompt += f"Special Requirements: {preferences['special_requirements']}\n"
        
        user_prompt += """
        Please provide:
        1. A day-by-day detailed itinerary with times, activities, and costs
        2. Accommodation recommendations matching the budget and style
        3. Food and restaurant suggestions
        4. Transportation tips
        5. Cultural and practical travel tips
        6. Emergency information
        
        Ensure the total estimated cost stays within the specified budget.
        Return the response in valid JSON format only.
        """
        
        return f"{system_prompt}\n\n{user_prompt}"
    
    def _parse_ai_response(self, response_text: str) -> Dict[str, Any]:
        """Parse and clean the AI response into structured JSON"""
        try:
            # Remove markdown code blocks
            cleaned_text = re.sub(r'```json\s*', '', response_text)
            cleaned_text = re.sub(r'\s*```', '', cleaned_text)
            cleaned_text = cleaned_text.strip()
            
            # Parse JSON
            itinerary_data = json.loads(cleaned_text)
            return itinerary_data
            
        except json.JSONDecodeError as e:
            # Fallback: try to extract JSON from text
            json_match = re.search(r'\{.*\}', cleaned_text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass
            
            # Final fallback: return structured error
            return {
                "error": "Failed to parse AI response",
                "raw_text": response_text[:500] + "..." if len(response_text) > 500 else response_text
            }
    
    def _enhance_itinerary_data(self, itinerary_data: Dict[str, Any], budget: float, 
                              preferences: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance itinerary data with additional calculations and validations"""
        
        if "error" in itinerary_data:
            return itinerary_data
        
        # Calculate total cost if not provided
        if "total_cost_estimate" not in itinerary_data and "itinerary" in itinerary_data:
            total_cost = 0
            for day in itinerary_data["itinerary"]:
                if "total_daily_cost" in day:
                    total_cost += day["total_daily_cost"]
                else:
                    # Estimate from activities
                    day_cost = 0
                    for time_slot in ["morning", "afternoon", "evening"]:
                        if time_slot in day and isinstance(day[time_slot], dict) and "cost" in day[time_slot]:
                            day_cost += day[time_slot]["cost"]
                    day["total_daily_cost"] = day_cost
                    total_cost += day_cost
            
            itinerary_data["total_cost_estimate"] = total_cost
        
        # Add budget analysis
        itinerary_data["budget_analysis"] = self._analyze_budget(itinerary_data, budget)
        
        # Add packing suggestions based on preferences and destinations
        if preferences:
            itinerary_data["packing_suggestions"] = self._generate_packing_suggestions(preferences, itinerary_data)
        
        # Add timeline validation
        itinerary_data["timeline_validation"] = self._validate_timeline(itinerary_data)
        
        return itinerary_data
    
    def _analyze_budget(self, itinerary_data: Dict[str, Any], total_budget: float) -> Dict[str, Any]:
        """Analyze budget utilization and provide recommendations"""
        estimated_cost = itinerary_data.get("total_cost_estimate", 0)
        budget_utilization = (estimated_cost / total_budget) * 100 if total_budget > 0 else 0
        
        analysis = {
            "total_budget": total_budget,
            "estimated_cost": estimated_cost,
            "budget_utilization_percent": round(budget_utilization, 1),
            "remaining_budget": total_budget - estimated_cost,
            "status": "within_budget" if estimated_cost <= total_budget else "over_budget"
        }
        
        # Add recommendations
        recommendations = []
        if budget_utilization > 110:
            recommendations.extend([
                "Consider reducing accommodation costs",
                "Look for free activities and attractions",
                "Eat at local restaurants instead of tourist spots",
                "Use public transportation instead of taxis"
            ])
        elif budget_utilization < 80:
            recommendations.extend([
                "Consider upgrading accommodations",
                "Add more paid activities or tours",
                "Try fine dining experiences",
                "Book premium transportation options"
            ])
        else:
            recommendations.append("Budget allocation is well balanced")
        
        analysis["recommendations"] = recommendations
        return analysis
    
    def _generate_packing_suggestions(self, preferences: Dict[str, Any], 
                                   itinerary_data: Dict[str, Any]) -> List[str]:
        """Generate packing suggestions based on preferences and itinerary"""
        suggestions = []
        
        # Basic essentials
        suggestions.extend([
            "Passport and travel documents",
            "Travel insurance information",
            "Credit cards and local currency",
            "Phone and charger",
            "Medications and first aid kit"
        ])
        
        # Weather-based suggestions
        if "destination" in itinerary_data:
            dest = itinerary_data["destination"].lower()
            if any(word in dest for word in ["beach", "tropical", "bali", "thailand"]):
                suggestions.extend(["Swimwear", "Sunscreen", "Beach towel", "Sandals"])
            elif any(word in dest for word in ["mountain", "alps", "hiking"]):
                suggestions.extend(["Hiking boots", "Warm layers", "Waterproof jacket", "Backpack"])
            elif any(word in dest for word in ["europe", "city", "paris", "rome"]):
                suggestions.extend(["Comfortable walking shoes", "Light jacket", "Day bag", "City map"])
        
        # Activity-based suggestions
        if preferences.get("interests"):
            interests = preferences["interests"]
            if "photography" in interests:
                suggestions.extend(["Camera", "Extra memory cards", "Tripod"])
            if "hiking" in interests:
                suggestions.extend(["Hiking shoes", "Water bottle", "Trail snacks"])
            if "swimming" in interests:
                suggestions.extend(["Swimwear", "Goggles", "Water shoes"])
        
        # Travel style suggestions
        travel_style = preferences.get("travel_style", "")
        if travel_style == "luxury":
            suggestions.extend(["Formal attire", "Quality luggage", "Travel accessories"])
        elif travel_style == "budget":
            suggestions.extend(["Reusable water bottle", "Snacks", "Multi-purpose items"])
        
        return suggestions
    
    def _validate_timeline(self, itinerary_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate the itinerary timeline for logical consistency"""
        validation = {
            "is_valid": True,
            "warnings": [],
            "total_days": 0,
            "total_activities": 0
        }
        
        if "itinerary" not in itinerary_data:
            validation["is_valid"] = False
            validation["warnings"].append("No itinerary data found")
            return validation
        
        itinerary = itinerary_data["itinerary"]
        validation["total_days"] = len(itinerary)
        
        for i, day in enumerate(itinerary, 1):
            day_activities = 0
            daily_hours = 0
            
            for time_slot in ["morning", "afternoon", "evening"]:
                if time_slot in day and isinstance(day[time_slot], dict):
                    day_activities += 1
                    if "duration_hours" in day[time_slot]:
                        daily_hours += day[time_slot]["duration_hours"]
            
            validation["total_activities"] += day_activities
            
            # Check for over-scheduling
            if daily_hours > 10:
                validation["warnings"].append(f"Day {i} may be over-scheduled ({daily_hours} hours)")
            
            # Check for empty days
            if day_activities == 0:
                validation["warnings"].append(f"Day {i} has no scheduled activities")
        
        return validation
    
    def optimize_itinerary_based_on_feedback(self, original_itinerary: Dict[str, Any], 
                                           feedback: str, constraints: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Optimize an existing itinerary based on user feedback
        
        Args:
            original_itinerary: The original itinerary to optimize
            feedback: User feedback for improvements
            constraints: Any new constraints to apply
            
        Returns:
            Optimized itinerary
        """
        prompt = f"""
        Optimize the following travel itinerary based on user feedback:
        
        ORIGINAL ITINERARY:
        {json.dumps(original_itinerary, indent=2)}
        
        USER FEEDBACK:
        {feedback}
        
        {f"ADDITIONAL CONSTRAINTS: {constraints}" if constraints else ""}
        
        Please provide an improved version of the itinerary addressing the feedback while maintaining the original structure.
        Return only the optimized JSON itinerary without additional commentary.
        """
        
        try:
            response = self.model.generate_content(prompt)
            optimized_data = self._parse_ai_response(response.text)
            return {
                "success": True,
                "original_itinerary": original_itinerary,
                "optimized_itinerary": optimized_data,
                "feedback_addressed": feedback
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "original_itinerary": original_itinerary
            }
    
    def generate_comparison_itineraries(self, destinations: List[str], duration_days: int,
                                      budget: float, styles: List[str] = None) -> Dict[str, Any]:
        """
        Generate multiple itinerary options for comparison
        
        Args:
            destinations: List of destinations
            duration_days: Trip duration
            budget: Total budget
            styles: List of itinerary styles to compare
            
        Returns:
            Dictionary with multiple itinerary options
        """
        if styles is None:
            styles = ["standard", "budget", "luxury", "adventure"]
        
        itineraries = {}
        
        for style in styles:
            if style in self.system_prompts:
                result = self.generate_itinerary(destinations, duration_days, budget, 
                                               itinerary_type=style)
                if result["success"]:
                    itineraries[style] = result["itinerary"]
        
        # Add comparison analysis
        comparison = self._compare_itineraries(itineraries, budget)
        
        return {
            "itinerary_options": itineraries,
            "comparison_analysis": comparison,
            "recommendation": self._recommend_best_itinerary(itineraries, comparison)
        }
    
    def _compare_itineraries(self, itineraries: Dict[str, Any], budget: float) -> Dict[str, Any]:
        """Compare multiple itinerary options"""
        comparison = {}
        
        for style, itinerary in itineraries.items():
            if "error" not in itinerary:
                cost = itinerary.get("total_cost_estimate", 0)
                days = len(itinerary.get("itinerary", []))
                
                comparison[style] = {
                    "estimated_cost": cost,
                    "days_covered": days,
                    "cost_per_day": cost / days if days > 0 else 0,
                    "activities_per_day": len(itinerary.get("itinerary", [{}])[0]) if itinerary.get("itinerary") else 0,
                    "budget_utilization": (cost / budget) * 100 if budget > 0 else 0
                }
        
        return comparison
    
    def _recommend_best_itinerary(self, itineraries: Dict[str, Any], 
                                comparison: Dict[str, Any]) -> str:
        """Recommend the best itinerary based on multiple factors"""
        if not itineraries:
            return "no_valid_itineraries"
        
        best_style = None
        best_score = -1
        
        for style, metrics in comparison.items():
            # Simple scoring: lower cost utilization + good activity density
            cost_score = max(0, 100 - metrics["budget_utilization"])
            activity_score = min(100, metrics["activities_per_day"] * 20)
            
            total_score = (cost_score * 0.6) + (activity_score * 0.4)
            
            if total_score > best_score:
                best_score = total_score
                best_style = style
        
        return best_style