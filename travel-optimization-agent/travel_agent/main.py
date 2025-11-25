#!/usr/bin/env python3
"""
Main entry point for the Travel Optimization Agent

This module provides a command-line interface and interactive demo
for the multi-destination travel optimization agent.
"""

import os
import sys
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.json import JSON
import json

# Add the parent directory to Python path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from travel_agent.agents import TravelOptimizationAgent
from travel_agent.utils.helpers import TravelHelpers

load_dotenv()

console = Console()

def main():
    """Main application function with interactive CLI"""
    console.print(Panel.fit(
        "🌍 Multi-Destination Travel Optimization Agent 🗺️\n"
        "Powered by LangGraph & Gemini AI",
        style="bold blue"
    ))
    
    # Check for API key
    if not os.getenv("GEMINI_API_KEY"):
        console.print(
            "❌ GEMINI_API_KEY environment variable not set!\n"
            "💡 Create a .env file with: GEMINI_API_KEY=your_key_here",
            style="red"
        )
        return
    
    # Initialize agent with progress indicator
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        progress.add_task(description="Initializing AI Agent...", total=None)
        
        try:
            agent = TravelOptimizationAgent()
            console.print("✅ AI Agent initialized successfully!", style="green")
        except Exception as e:
            console.print(f"❌ Failed to initialize agent: {e}", style="red")
            return
    
    # Display agent capabilities
    display_agent_capabilities(agent)
    
    # Run demo queries
    run_demo_queries(agent)
    
    # Interactive mode
    run_interactive_mode(agent)

def display_agent_capabilities(agent: TravelOptimizationAgent):
    """Display the agent's capabilities and tools"""
    status = agent.get_agent_status()
    
    console.print("\n🛠️ Agent Capabilities:", style="bold cyan")
    
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Component", style="cyan")
    table.add_column("Details", style="white")
    
    table.add_row("LLM Model", status["llm_model"])
    table.add_row("Tools Available", str(status["tools_available"]))
    table.add_row("Graph Structure", status["graph_structure"])
    table.add_row("Status", status["status"])
    
    console.print(table)
    
    console.print("\n🎯 Available Tools:", style="bold yellow")
    for i, capability in enumerate(status["capabilities"], 1):
        console.print(f"  {i}. {capability}")

def run_demo_queries(agent: TravelOptimizationAgent):
    """Run pre-defined demo queries to showcase agent capabilities"""
    console.print("\n🎭 Running Demo Queries...", style="bold green")
    
    demo_queries = [
        {
            "name": "European Adventure",
            "query": "Plan a 10-day trip to Paris, Rome, and Barcelona with a $4000 budget. I love history, food, and architecture.",
            "destinations": ["Paris, France", "Rome, Italy", "Barcelona, Spain"],
            "budget": 4000,
            "preferences": {
                "interests": ["history", "food", "architecture"],
                "travel_style": "moderate",
                "accommodation": "hotel"
            }
        },
        {
            "name": "Asian Explorer", 
            "query": "Create a 2-week itinerary for Tokyo, Bangkok, and Bali with $3000. I enjoy temples, street food, and beaches.",
            "destinations": ["Tokyo, Japan", "Bangkok, Thailand", "Bali, Indonesia"],
            "budget": 3000,
            "preferences": {
                "interests": ["temples", "street food", "beaches"],
                "travel_style": "budget",
                "accommodation": "hostel"
            }
        },
        {
            "name": "Luxury Getaway",
            "query": "Plan a luxury 7-day trip to Dubai and Maldives with $8000 budget. I want premium experiences and relaxation.",
            "destinations": ["Dubai, UAE", "Maldives"],
            "budget": 8000,
            "preferences": {
                "interests": ["luxury", "relaxation", "beaches"],
                "travel_style": "luxury", 
                "accommodation": "luxury"
            }
        }
    ]
    
    for i, demo in enumerate(demo_queries, 1):
        console.print(f"\n📋 Demo {i}: {demo['name']}", style="bold cyan")
        console.print(f"💬 Query: {demo['query']}", style="white")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
        ) as progress:
            progress.add_task(description="Processing travel request...", total=None)
            
            try:
                result = agent.process_travel_request(
                    user_input=demo["query"],
                    destinations=demo["destinations"],
                    budget=demo["budget"],
                    preferences=demo["preferences"]
                )
                
                display_demo_results(result, demo["name"])
                
            except Exception as e:
                console.print(f"❌ Error in demo {i}: {e}", style="red")

def display_demo_results(result: dict, demo_name: str):
    """Display formatted results for demo queries"""
    if not result["success"]:
        console.print(f"❌ Failed: {result.get('error', 'Unknown error')}", style="red")
        return
    
    console.print(f"\n🎉 {demo_name} - Optimization Complete!", style="bold green")
    
    # Executive Summary
    summary = result["executive_summary"]
    console.print(Panel(
        f"🌍 {summary['trip_overview']}\n"
        f"💰 Total Budget: ${summary['total_budget']:,.2f}\n"
        f"📍 Destinations: {', '.join(summary['destinations_covered'])}\n"
        f"🏆 Optimization Score: {result['optimization_score']['overall_score']}/100 "
        f"({result['optimization_score']['rating']})",
        title="📊 Executive Summary",
        style="green"
    ))
    
    # Budget Allocation
    if result["travel_plan"]["budget_allocation"]:
        table = Table(title="💰 Budget Allocation", show_header=True, header_style="bold magenta")
        table.add_column("Destination", style="cyan")
        table.add_column("Allocated Budget", style="green")
        
        for destination, amount in result["travel_plan"]["budget_allocation"].items():
            table.add_row(destination, f"${amount:,.2f}")
        
        console.print(table)
    
    # Key Recommendations
    if result["recommendations"]:
        console.print("\n💡 Key Recommendations:", style="bold yellow")
        for rec in result["recommendations"][:3]:  # Show top 3
            priority_icon = "🔴" if rec["priority"] == "high" else "🟡" if rec["priority"] == "medium" else "🟢"
            console.print(f"  {priority_icon} {rec['message']}")
            console.print(f"     💡 {rec['suggestion']}")
    
    # Optimization Score Breakdown
    score_data = result["optimization_score"]
    console.print(f"\n📈 Optimization Score: {score_data['overall_score']}/100 ({score_data['rating']})", 
                  style="bold cyan")
    for factor in score_data["score_breakdown"]:
        console.print(f"  ✓ {factor}")

def run_interactive_mode(agent: TravelOptimizationAgent):
    """Run interactive mode for custom travel planning"""
    console.print("\n" + "="*60, style="blue")
    console.print("💬 Interactive Travel Planning Mode", style="bold blue")
    console.print("="*60, style="blue")
    
    while True:
        try:
            console.print("\n🎯 What would you like to do?", style="bold")
            console.print("1. Plan a new multi-destination trip")
            console.print("2. View agent status and capabilities") 
            console.print("3. Run another demo")
            console.print("4. Exit")
            
            choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4"], default="1")
            
            if choice == "1":
                plan_custom_trip(agent)
            elif choice == "2":
                display_agent_capabilities(agent)
            elif choice == "3":
                run_demo_queries(agent)
            elif choice == "4":
                console.print("\n👋 Thank you for using the Travel Optimization Agent!", style="bold blue")
                break
                
        except KeyboardInterrupt:
            console.print("\n\n👋 Goodbye!", style="bold blue")
            break
        except Exception as e:
            console.print(f"❌ Error: {e}", style="red")

def plan_custom_trip(agent: TravelOptimizationAgent):
    """Interactive custom trip planning"""
    console.print("\n🗺️ Let's Plan Your Custom Trip!", style="bold green")
    
    # Get trip details
    destinations_input = Prompt.ask("📍 Enter destinations (comma separated)")
    destinations = [dest.strip() for dest in destinations_input.split(",") if dest.strip()]
    
    if not destinations:
        console.print("❌ Please enter at least one destination", style="red")
        return
    
    budget = float(Prompt.ask("💰 Enter total budget ($)"))
    
    # Get preferences
    preferences = {}
    
    if Confirm.ask("🎯 Do you have specific interests?"):
        interests_input = Prompt.ask("Enter interests (comma separated)", default="sightseeing, food, culture")
        preferences["interests"] = [interest.strip() for interest in interests_input.split(",")]
    
    if Confirm.ask("🚶 Do you have a travel style preference?"):
        travel_style = Prompt.ask(
            "Travel style", 
            choices=["budget", "moderate", "luxury", "backpacker"],
            default="moderate"
        )
        preferences["travel_style"] = travel_style
    
    if Confirm.ask("🏨 Do you have accommodation preferences?"):
        accommodation = Prompt.ask(
            "Accommodation type",
            choices=["hostel", "hotel", "luxury", "vacation_rental"],
            default="hotel"
        )
        preferences["accommodation"] = accommodation
    
    # Build user query
    user_query = f"Plan a trip to {', '.join(destinations)} with ${budget:,.2f} budget"
    if preferences.get("interests"):
        user_query += f". Interests: {', '.join(preferences['interests'])}"
    if preferences.get("travel_style"):
        user_query += f". Travel style: {preferences['travel_style']}"
    
    console.print(f"\n💬 Your request: {user_query}", style="white")
    
    # Process the request
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        progress.add_task(description="Optimizing your travel plan...", total=None)
        
        try:
            result = agent.process_travel_request(
                user_input=user_query,
                destinations=destinations,
                budget=budget,
                preferences=preferences
            )
            
            display_custom_trip_results(result)
            
        except Exception as e:
            console.print(f"❌ Error processing request: {e}", style="red")

def display_custom_trip_results(result: dict):
    """Display results for custom trip planning"""
    if not result["success"]:
        console.print(f"❌ Planning failed: {result.get('error', 'Unknown error')}", style="red")
        return
    
    console.print("\n🎉 Your Custom Travel Plan is Ready!", style="bold green")
    
    # Quick overview
    summary = result["executive_summary"]
    console.print(Panel(
        f"🌍 {summary['trip_overview']}\n"
        f"💰 Total Budget: ${summary['total_budget']:,.2f}\n"
        f"🏆 Optimization Score: {result['optimization_score']['overall_score']}/100",
        title="📊 Quick Overview",
        style="green"
    ))
    
    # Detailed sections
    if Confirm.ask("\n📋 Show detailed budget allocation?"):
        display_detailed_budget(result["travel_plan"]["budget_allocation"])
    
    if Confirm.ask("🗓️ Show itinerary highlights?"):
        display_itinerary_highlights(result["travel_plan"]["optimized_itinerary"])
    
    if Confirm.ask("💡 Show key recommendations?"):
        display_recommendations(result["recommendations"])
    
    if Confirm.ask("🚀 Show next steps?"):
        display_next_steps(result["next_steps"])
    
    # Save option
    if Confirm.ask("💾 Save this travel plan to file?"):
        save_travel_plan(result)

def display_detailed_budget(budget_allocation: dict):
    """Display detailed budget allocation"""
    if not budget_allocation:
        console.print("No budget data available", style="yellow")
        return
    
    table = Table(title="💰 Detailed Budget Allocation", show_header=True, header_style="bold magenta")
    table.add_column("Destination", style="cyan")
    table.add_column("Allocated", style="green")
    table.add_column("Percentage", style="blue")
    
    total = sum(budget_allocation.values())
    
    for destination, amount in budget_allocation.items():
        percentage = (amount / total) * 100 if total > 0 else 0
        table.add_row(
            destination,
            f"${amount:,.2f}",
            f"{percentage:.1f}%"
        )
    
    table.add_row(
        "[bold]TOTAL[/bold]",
        f"[bold]${total:,.2f}[/bold]",
        "100%"
    )
    
    console.print(table)

def display_itinerary_highlights(itinerary: dict):
    """Display itinerary highlights"""
    if not itinerary or "itinerary" not in itinerary:
        console.print("No itinerary data available", style="yellow")
        return
    
    days = itinerary["itinerary"]
    console.print(f"\n🗓️ Itinerary Highlights ({len(days)} days):", style="bold cyan")
    
    for i, day in enumerate(days[:3], 1):  # Show first 3 days
        console.print(f"\n📅 Day {i}: {day.get('theme', 'Exploring')}")
        
        for time_slot in ["morning", "afternoon", "evening"]:
            if time_slot in day and isinstance(day[time_slot], dict):
                activity = day[time_slot]
                console.print(f"   🕒 {time_slot.title()}: {activity.get('activity', 'Activity')}")
    
    if len(days) > 3:
        console.print(f"\n... and {len(days) - 3} more days of adventures!")
    
    # Show total cost if available
    if "total_cost_estimate" in itinerary:
        console.print(f"\n💰 Estimated Total Cost: ${itinerary['total_cost_estimate']:,.2f}")

def display_recommendations(recommendations: list):
    """Display key recommendations"""
    if not recommendations:
        console.print("No specific recommendations", style="yellow")
        return
    
    console.print("\n💡 Key Recommendations:", style="bold yellow")
    
    # Group by priority
    high_priority = [r for r in recommendations if r["priority"] == "high"]
    medium_priority = [r for r in recommendations if r["priority"] == "medium"]
    low_priority = [r for r in recommendations if r["priority"] == "low"]
    
    if high_priority:
        console.print("\n🔴 High Priority:", style="bold red")
        for rec in high_priority:
            console.print(f"  • {rec['message']}")
            console.print(f"    💡 {rec['suggestion']}")
    
    if medium_priority:
        console.print("\n🟡 Medium Priority:", style="bold yellow")
        for rec in medium_priority:
            console.print(f"  • {rec['message']}")
            console.print(f"    💡 {rec['suggestion']}")
    
    if low_priority:
        console.print("\n🟢 Low Priority:", style="bold green")
        for rec in low_priority:
            console.print(f"  • {rec['message']}")
            console.print(f"    💡 {rec['suggestion']}")

def display_next_steps(next_steps: list):
    """Display next steps"""
    if not next_steps:
        return
    
    console.print("\n🚀 Recommended Next Steps:", style="bold cyan")
    for i, step in enumerate(next_steps, 1):
        console.print(f"  {i}. {step}")

def save_travel_plan(result: dict):
    """Save travel plan to JSON file"""
    try:
        filename = Prompt.ask("💾 Enter filename to save", default="my_travel_plan.json")
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        console.print(f"✅ Travel plan saved as {filename}", style="green")
        
    except Exception as e:
        console.print(f"❌ Failed to save file: {e}", style="red")

if __name__ == "__main__":
    main()