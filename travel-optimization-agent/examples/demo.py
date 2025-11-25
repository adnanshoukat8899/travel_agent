#!/usr/bin/env python3
"""
Demo script for the Travel Optimization Agent

This script demonstrates the capabilities of the multi-destination
travel optimization agent with realistic examples.
"""

import os
import sys
import json
from dotenv import load_dotenv

# Add the parent directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from travel_agent.agents import TravelOptimizationAgent
from travel_agent.tools import (
    WeatherTool,
    AttractionsTool,
    BudgetTool,
    RoutingTool
)

load_dotenv()

def run_basic_demo():
    """Run a basic demo of individual tools"""
    print("🔧 Testing Individual Tools...")
    print("=" * 50)
    
    # Test Weather Tool
    print("\n🌤️ Weather Tool Demo:")
    weather_tool = WeatherTool()
    weather_data = weather_tool.get_weather_forecast("Paris, France", "2024-07-15")
    print(f"Paris weather: {weather_data['temperature_c']}°C, {weather_data['condition']}")
    
    # Test Attractions Tool
    print("\n🏛️ Attractions Tool Demo:")
    attractions_tool = AttractionsTool()
    attractions = attractions_tool.get_tourist_attractions(
        "Paris", 
        interests=["museum", "landmark"]
    )
    print(f"Found {attractions['total_attractions']} attractions in Paris")
    for attr in attractions["attractions"][:3]:
        print(f"  - {attr['name']} (${attr['cost']})")
    
    # Test Budget Tool
    print("\n💰 Budget Tool Demo:")
    budget_tool = BudgetTool()
    budget_plan = budget_tool.optimize_budget_allocation(
        ["Paris, France", "Rome, Italy"],
        5000,
        {"start": "2024-07-01", "end": "2024-07-10"}
    )
    for destination, allocation in budget_plan["allocations"].items():
        print(f"  {destination}: ${allocation}")
    
    # Test Routing Tool
    print("\n🛣️ Routing Tool Demo:")
    routing_tool = RoutingTool()
    routes = routing_tool.calculate_travel_routes(
        ["Paris, France", "Rome, Italy", "Barcelona, Spain"],
        "2024-07-01"
    )
    print(f"Optimal sequence: {' → '.join(routes['optimal_sequence'])}")
    print(f"Total travel cost: ${routes['total_travel_cost']}")

def run_agent_demo():
    """Run a comprehensive demo using the full agent"""
    print("\n" + "=" * 60)
    print("🤖 Travel Optimization Agent - Full Demo")
    print("=" * 60)
    
    # Initialize the agent
    print("\n🚀 Initializing Travel Optimization Agent...")
    agent = TravelOptimizationAgent()
    
    # Demo 1: European Adventure
    print("\n🎭 Demo 1: European Adventure")
    print("-" * 30)
    
    europe_result = agent.process_travel_request(
        user_input="Plan a 10-day trip to Paris, Rome, and Barcelona with $4000 budget. "
                  "I love history, food, and architecture.",
        destinations=["Paris, France", "Rome, Italy", "Barcelona, Spain"],
        budget=4000,
        preferences={
            "interests": ["history", "food", "architecture"],
            "travel_style": "moderate",
            "accommodation": "hotel"
        }
    )
    
    display_agent_results(europe_result, "European Adventure")
    
    # Demo 2: Asian Explorer
    print("\n🎭 Demo 2: Asian Explorer")
    print("-" * 30)
    
    asia_result = agent.process_travel_request(
        user_input="Create a 2-week itinerary for Tokyo, Bangkok, and Bali with $3000. "
                  "I enjoy temples, street food, and beaches.",
        destinations=["Tokyo, Japan", "Bangkok, Thailand", "Bali, Indonesia"],
        budget=3000,
        preferences={
            "interests": ["temples", "street food", "beaches"],
            "travel_style": "budget",
            "accommodation": "hostel"
        }
    )
    
    display_agent_results(asia_result, "Asian Explorer")
    
    # Demo 3: Luxury Getaway
    print("\n🎭 Demo 3: Luxury Getaway")
    print("-" * 30)
    
    luxury_result = agent.process_travel_request(
        user_input="Plan a luxury 7-day trip to Dubai and Maldives with $8000 budget. "
                  "I want premium experiences and relaxation.",
        destinations=["Dubai, UAE", "Maldives"],
        budget=8000,
        preferences={
            "interests": ["luxury", "relaxation", "beaches"],
            "travel_style": "luxury",
            "accommodation": "luxury"
        }
    )
    
    display_agent_results(luxury_result, "Luxury Getaway")
    
    return [europe_result, asia_result, luxury_result]

def display_agent_results(result, demo_name):
    """Display formatted results from agent processing"""
    if not result["success"]:
        print(f"❌ {demo_name} failed: {result.get('error', 'Unknown error')}")
        return
    
    print(f"✅ {demo_name} - Optimization Complete!")
    
    # Executive Summary
    summary = result["executive_summary"]
    print(f"   🌍 {summary['trip_overview']}")
    print(f"   💰 Total Budget: ${summary['total_budget']:,.2f}")
    print(f"   📍 Destinations: {', '.join(summary['destinations_covered'])}")
    
    # Optimization Score
    score = result["optimization_score"]
    print(f"   🏆 Optimization Score: {score['overall_score']}/100 ({score['rating']})")
    
    # Budget Allocation
    budget_data = result["travel_plan"]["budget_allocation"]
    if budget_data:
        print("   💸 Budget Allocation:")
        for dest, amount in budget_data.items():
            print(f"      - {dest}: ${amount:,.2f}")
    
    # Key Recommendations
    recommendations = result["recommendations"]
    if recommendations:
        print("   💡 Key Recommendations:")
        for rec in recommendations[:2]:  # Show top 2
            print(f"      - {rec['message']}")
    
    # Save detailed results
    filename = f"{demo_name.lower().replace(' ', '_')}_results.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"   💾 Detailed results saved to: {filename}")

def run_tool_comparison():
    """Compare different tool configurations"""
    print("\n" + "=" * 60)
    print("🔬 Tool Comparison Demo")
    print("=" * 60)
    
    budget_tool = BudgetTool()
    
    # Compare different travel styles
    scenarios = [
        {
            "name": "Budget Travel",
            "preferences": {"travel_style": "budget", "accommodation": "hostel"}
        },
        {
            "name": "Moderate Travel", 
            "preferences": {"travel_style": "moderate", "accommodation": "hotel"}
        },
        {
            "name": "Luxury Travel",
            "preferences": {"travel_style": "luxury", "accommodation": "luxury"}
        }
    ]
    
    comparison = budget_tool.compare_budget_scenarios(
        destinations=["Paris, France", "Rome, Italy"],
        total_budget=5000,
        scenarios=scenarios
    )
    
    print(f"\n💰 Budget Comparison for $5,000 trip:")
    for scenario_name, scenario_data in comparison["scenario_comparison"].items():
        print(f"\n  {scenario_data['preferences']['travel_style'].title()} Style:")
        print(f"    Efficiency Score: {scenario_data['efficiency_score']}/100")
        for dest, alloc in scenario_data["allocations"].items():
            print(f"    - {dest}: ${alloc:,.2f}")
    
    print(f"\n🎯 Best Option: {comparison['best_scenario'].replace('_', ' ').title()}")

def run_performance_test():
    """Test performance and error handling"""
    print("\n" + "=" * 60)
    print("⚡ Performance & Error Handling Test")
    print("=" * 60)
    
    agent = TravelOptimizationAgent()
    
    # Test cases with potential issues
    test_cases = [
        {
            "name": "Single Destination",
            "input": "Plan a trip to Paris with $1000",
            "destinations": ["Paris, France"],
            "budget": 1000
        },
        {
            "name": "Very Low Budget",
            "input": "Plan trip to Tokyo and Bangkok with $500",
            "destinations": ["Tokyo, Japan", "Bangkok, Thailand"],
            "budget": 500
        },
        {
            "name": "Many Destinations", 
            "input": "Visit 5 European cities with $3000",
            "destinations": [
                "Paris, France", "London, UK", "Rome, Italy", 
                "Berlin, Germany", "Amsterdam, Netherlands"
            ],
            "budget": 3000
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🧪 Testing: {test_case['name']}")
        try:
            result = agent.process_travel_request(
                user_input=test_case["input"],
                destinations=test_case["destinations"],
                budget=test_case["budget"]
            )
            
            if result["success"]:
                score = result["optimization_score"]["overall_score"]
                print(f"   ✅ Success! Score: {score}/100")
            else:
                print(f"   ❌ Failed: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"   💥 Exception: {e}")

def main():
    """Main demo function"""
    print("🌍 Travel Optimization Agent - Comprehensive Demo")
    print("This demo will show the capabilities of our AI travel agent.")
    
    # Run individual tool demos
    run_basic_demo()
    
    # Run full agent demo
    results = run_agent_demo()
    
    # Run tool comparisons
    run_tool_comparison()
    
    # Run performance tests
    run_performance_test()
    
    print("\n" + "=" * 60)
    print("🎉 Demo Completed Successfully!")
    print("=" * 60)
    
    # Summary
    successful_demos = sum(1 for result in results if result["success"])
    print(f"\n📊 Demo Summary:")
    print(f"   ✅ Successful agent runs: {successful_demos}/{len(results)}")
    print(f"   🛠️  Tools tested: 5 (Weather, Attractions, Budget, Routing, AI)")
    print(f"   🌍 Destinations covered: 8 different locations")
    print(f"   💰 Budget ranges: $500 - $8,000")
    
    print("\n📁 Generated files:")
    print("   - european_adventure_results.json")
    print("   - asian_explorer_results.json") 
    print("   - luxury_getaway_results.json")
    
    print("\n🚀 Next steps:")
    print("   1. Review the generated JSON files for detailed itineraries")
    print("   2. Run 'python main.py' for interactive mode")
    print("   3. Check tests with 'pytest tests/'")
    print("   4. Explore the code structure in travel_agent/ directory")

if __name__ == "__main__":
    main()