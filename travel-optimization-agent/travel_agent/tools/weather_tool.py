import requests
from typing import Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

class WeatherTool:
    """Tool for getting weather forecasts for travel destinations"""
    
    def __init__(self):
        self.api_key = os.getenv("19af5abbec9dc193601019ef9dbb8091")
        self.base_url = "http://api.openweathermap.org/data/2.5"
    
    def get_weather_forecast(self, location: str, date: str) -> Dict[str, Any]:
        """
        Get weather forecast for a location and date
        
        Args:
            location: City name or coordinates
            date: Date in YYYY-MM-DD format
            
        Returns:
            Dictionary with weather information
        """
        try:
            # For now, we'll use mock data since we don't have OpenWeather API key
            # In production, you would use real API calls
            return self._get_mock_weather_data(location, date)
            
        except Exception as e:
            return {
                "location": location,
                "date": date,
                "error": f"Weather data unavailable: {str(e)}",
                "suitable_for_travel": True  # Default to True if data unavailable
            }
    
    def _get_mock_weather_data(self, location: str, date: str) -> Dict[str, Any]:
        """Generate mock weather data based on location and season"""
        # Simple mock data - in real implementation, use OpenWeatherMap API
        location_lower = location.lower()
        
        # Determine base temperature based on location type
        if any(word in location_lower for word in ['beach', 'tropical', 'bali', 'thailand']):
            base_temp = 28
            condition = "sunny"
        elif any(word in location_lower for word in ['mountain', 'alps', 'switzerland']):
            base_temp = 15
            condition = "partly_cloudy"
        elif any(word in location_lower for word in ['europe', 'paris', 'rome', 'london']):
            base_temp = 20
            condition = "clear"
        else:
            base_temp = 22
            condition = "clear"
        
        # Adjust based on season (mock seasonal adjustment)
        month = int(date.split('-')[1]) if '-' in date else 6
        if month in [12, 1, 2]:  # Winter
            base_temp -= 10
            condition = "cold" if base_temp < 10 else "chilly"
        elif month in [6, 7, 8]:  # Summer
            base_temp += 5
            condition = "hot" if base_temp > 25 else "warm"
        
        return {
            "location": location,
            "date": date,
            "temperature_c": base_temp,
            "condition": condition,
            "precipitation_chance": 20 if condition in ["rainy", "cloudy"] else 10,
            "humidity": 65,
            "wind_speed_kmh": 15,
            "suitable_for_travel": True,
            "recommendations": self._generate_weather_recommendations(condition, base_temp)
        }
    
    def _generate_weather_recommendations(self, condition: str, temperature: float) -> List[str]:
        """Generate travel recommendations based on weather conditions"""
        recommendations = []
        
        if condition in ["rainy", "stormy"]:
            recommendations.append("Pack waterproof clothing and umbrella")
            recommendations.append("Consider indoor activities")
        elif condition in ["sunny", "hot"]:
            recommendations.append("Pack sunscreen and light clothing")
            recommendations.append("Stay hydrated")
        elif condition in ["cold", "snowy"]:
            recommendations.append("Pack warm clothing and layers")
            recommendations.append("Check for possible travel disruptions")
        
        if temperature > 30:
            recommendations.append("Avoid outdoor activities during peak sun hours")
        elif temperature < 5:
            recommendations.append("Be prepared for possible icy conditions")
        
        return recommendations
    
    def check_travel_suitability(self, locations: List[str], dates: List[str]) -> Dict[str, Any]:
        """
        Check if weather conditions are suitable for travel to multiple locations
        
        Args:
            locations: List of destination names
            dates: List of dates corresponding to each location
            
        Returns:
            Dictionary with suitability analysis for each location
        """
        suitability_report = {}
        
        for location, date in zip(locations, dates):
            weather_data = self.get_weather_forecast(location, date)
            suitability_report[location] = {
                "weather": weather_data,
                "suitable": weather_data.get("suitable_for_travel", True),
                "recommendations": weather_data.get("recommendations", [])
            }
        
        return {
            "overall_suitable": all(suitability_report[loc]["suitable"] for loc in suitability_report),
            "detailed_report": suitability_report
        }