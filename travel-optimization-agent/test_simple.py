import os
import sys
from dotenv import load_dotenv

# Add the travel_agent package to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

def test_tools():
    """Test each tool individually."""
    print("Testing Travel Tools...")
    
    # Test Weather Tool
    from travel_agent.tools.weather_tool import WeatherTool
    weather_tool = WeatherTool()
    weather_data = weather_tool.get_weather_forecast("Paris, France", "2024-07-15")
    print("✅ Weather Tool Works!")
    print(f"   Paris weather: {weather_data['temperature_c']}°C, {weather_data['condition']}")
    
    # Test Attractions Tool
    from travel_agent.tools.attractions_tool import AttractionsTool
    attractions_tool = AttractionsTool()
    attractions = attractions_tool.get_tourist_attractions("Paris", interests=["museum"])
    print("✅ Attractions Tool Works!")
    print(f"   Found {attractions['total_attractions']} attractions in Paris")
    
    # Test Budget Tool
    from travel_agent.tools.budget_tool import BudgetTool
    budget_tool = BudgetTool()
    budget_plan = budget_tool.optimize_budget_allocation(
        ["Paris, France", "Rome, Italy"],
        5000,
        {"start": "2024-07-01", "end": "2024-07-10"}
    )
    print("✅ Budget Tool Works!")
    print(f"   Paris: ${budget_plan['allocations']['Paris, France']}")
    print(f"   Rome: ${budget_plan['allocations']['Rome, Italy']}")
    
    # Test Routing Tool
    from travel_agent.tools.routing_tool import RoutingTool
    routing_tool = RoutingTool()
    routes = routing_tool.calculate_travel_routes(
        ["Paris, France", "Rome, Italy"],
        "2024-07-01"
    )
    print("✅ Routing Tool Works!")
    print(f"   Optimal sequence: {routes['optimal_sequence']}")
    
    # Test AI Itinerary Tool (requires Gemini API key)
    from travel_agent.tools.ai_itinerary_tool import AIItineraryTool
    itinerary_tool = AIItineraryTool()
    print("✅ AI Itinerary Tool Initialized!")
    
    print("\n🎉 All tools are working correctly!")

if __name__ == "__main__":
    test_tools()