import os
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# LangGraph imports
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import Tool
from langchain.schema import HumanMessage, SystemMessage

# Local imports
from travel_agent.state import AgentState
from travel_agent.tools import (
    WeatherTool, 
    AttractionsTool, 
    BudgetTool, 
    RoutingTool, 
    AIItineraryTool
)
from travel_agent.utils.helpers import TravelHelpers

load_dotenv()

class TravelOptimizationAgent:
    """
    Multi-destination travel optimization agent using LangGraph framework.
    
    This agent integrates multiple tools to create optimized travel itineraries
    with weather considerations, budget optimization, route planning, and AI-generated content.
    """
    
    def __init__(self):
        """Initialize the travel optimization agent with all tools and LangGraph setup."""
        self.llm = self._initialize_llm()
        self.tools = self._initialize_tools()
        self.langgraph_tools = self._create_langgraph_tools()
        self.llm_with_tools = self.llm.bind_tools(self.langgraph_tools)
        self.graph = self._create_agent_graph()
    
    def _initialize_llm(self) -> ChatGoogleGenerativeAI:
        """Initialize the Gemini LLM with API key."""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set")
        
        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-001",
            google_api_key=api_key,
            temperature=0.3,
            max_tokens=2048
        )
    
    def _initialize_tools(self) -> Dict[str, Any]:
        """Initialize all the travel planning tools."""
        return {
            "weather": WeatherTool(),
            "attractions": AttractionsTool(),
            "budget": BudgetTool(),
            "routing": RoutingTool(),
            "itinerary_ai": AIItineraryTool(),
            "helpers": TravelHelpers()
        }
    
    def _create_langgraph_tools(self) -> List[Tool]:
        """Create LangGraph-compatible tools from our tool classes."""
        return [
            Tool(
                name="get_weather_forecast",
                func=self.tools["weather"].get_weather_forecast,
                description="Get weather forecast for a specific location and date. Useful for planning outdoor activities and packing."
            ),
            Tool(
                name="check_travel_suitability",
                func=self.tools["weather"].check_travel_suitability,
                description="Check if weather conditions are suitable for travel to multiple locations. Returns detailed weather analysis."
            ),
            Tool(
                name="get_tourist_attractions",
                func=self.tools["attractions"].get_tourist_attractions,
                description="Find tourist attractions and points of interest based on location and user interests. Returns filtered attractions with costs and durations."
            ),
            Tool(
                name="recommend_daily_itinerary",
                func=self.tools["attractions"].recommend_daily_itinerary,
                description="Recommend a daily itinerary of attractions for a location based on interests, budget, and available time."
            ),
            Tool(
                name="optimize_budget_allocation",
                func=self.tools["budget"].optimize_budget_allocation,
                description="Optimize budget allocation across multiple destinations considering cost indices and travel style."
            ),
            Tool(
                name="calculate_daily_budget",
                func=self.tools["budget"].calculate_daily_budget,
                description="Calculate daily budget breakdown for a specific destination with category allocations."
            ),
            Tool(
                name="compare_budget_scenarios",
                func=self.tools["budget"].compare_budget_scenarios,
                description="Compare different budget allocation scenarios to find the most efficient option."
            ),
            Tool(
                name="calculate_travel_routes",
                func=self.tools["routing"].calculate_travel_routes,
                description="Calculate optimal travel routes between multiple destinations with transport recommendations and costs."
            ),
            Tool(
                name="calculate_multi_city_options",
                func=self.tools["routing"].calculate_multi_city_options,
                description="Calculate multiple routing options with different optimization criteria (fastest, cheapest, most comfortable)."
            ),
            Tool(
                name="get_transport_guidelines",
                func=self.tools["routing"].get_transport_guidelines,
                description="Get detailed transport guidelines for a specific route including booking tips and baggage information."
            ),
            Tool(
                name="generate_itinerary",
                func=self.tools["itinerary_ai"].generate_itinerary,
                description="Generate detailed travel itinerary using AI. Takes destinations, duration, budget, and preferences to create comprehensive plans."
            ),
            Tool(
                name="optimize_itinerary_based_on_feedback",
                func=self.tools["itinerary_ai"].optimize_itinerary_based_on_feedback,
                description="Optimize an existing itinerary based on user feedback and constraints."
            ),
            Tool(
                name="generate_comparison_itineraries",
                func=self.tools["itinerary_ai"].generate_comparison_itineraries,
                description="Generate multiple itinerary options for comparison across different travel styles."
            ),
            Tool(
                name="validate_travel_dates",
                func=self.tools["helpers"].validate_travel_dates,
                description="Validate travel dates and calculate trip duration, season, and weekend days."
            ),
            Tool(
                name="calculate_packing_score",
                func=self.tools["helpers"].calculate_packing_score,
                description="Calculate packing efficiency score based on itinerary and preferences."
            ),
            Tool(
                name="generate_travel_checklist",
                func=self.tools["helpers"].generate_travel_checklist,
                description="Generate comprehensive travel checklist based on trip duration and travel style."
            ),
            Tool(
                name="calculate_carbon_footprint",
                func=self.tools["helpers"].calculate_carbon_footprint,
                description="Calculate estimated carbon footprint for the trip with offset suggestions."
            )
        ]
    
    def _create_agent_graph(self) -> StateGraph:
        """
        Create the LangGraph workflow for the travel optimization agent.
        
        The graph follows this flow:
        START → Agent (decide action) → Tools (execute) → Agent (synthesize) → END
        """
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._agent_node)
        workflow.add_node("tools", ToolNode(self.langgraph_tools))
        
        # Define the graph flow
        workflow.set_entry_point("agent")
        
        workflow.add_conditional_edges(
            "agent",
            self._should_continue_to_tools,
            {
                "continue": "tools",
                "end": END
            }
        )
        
        workflow.add_edge("tools", "agent")
        
        return workflow.compile()
    
    def _agent_node(self, state: AgentState) -> Dict[str, Any]:
        """
        Agent node that decides which tools to use based on the current state.
        
        This is where the LLM reasons about what information is needed
        and which tools to invoke to gather that information.
        """
        messages = state["messages"]
        
        # System prompt that guides the agent's behavior
        system_prompt = SystemMessage(content="""You are a sophisticated multi-destination travel optimization expert. 
        Your goal is to create comprehensive, optimized travel itineraries by intelligently using available tools.

        CORE RESPONSIBILITIES:
        1. Understand user travel requirements (destinations, budget, dates, preferences)
        2. Use appropriate tools to gather necessary information
        3. Synthesize information from multiple tools
        4. Provide optimized travel recommendations

        TOOL USAGE STRATEGY:
        - Start by understanding destinations, dates, and budget
        - Check weather suitability for planned dates
        - Optimize budget allocation across destinations
        - Calculate optimal travel routes
        - Find attractions matching user interests
        - Generate detailed AI itineraries
        - Provide packing and preparation advice

        Always think step by step and provide comprehensive, practical travel advice.
        Use the available tools to gather real data rather than making assumptions.
        """)
        
        # Prepare messages for LLM (system prompt + conversation history)
        llm_messages = [system_prompt] + messages
        
        try:
            # Get LLM response with tool binding
            response = self.llm_with_tools.invoke(llm_messages)
            
            # Update state with the agent's response
            return {"messages": [response]}
            
        except Exception as e:
            # Handle errors gracefully
            error_message = HumanMessage(content=f"Error in agent processing: {str(e)}")
            return {"messages": [error_message]}
    
    def _should_continue_to_tools(self, state: AgentState) -> str:
        """
        Determine if the agent should continue to tools or end the conversation.
        
        Returns:
            "continue" if tools should be invoked, "end" if conversation should end
        """
        last_message = state["messages"][-1]
        
        # Check if the last message has tool calls
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "continue"
        
        # Check if we have enough information to provide a complete response
        if self._has_sufficient_information(state):
            return "end"
        
        # Default to continuing if we're still gathering information
        return "continue"
    
    def _has_sufficient_information(self, state: AgentState) -> bool:
        """
        Check if we have gathered sufficient information to provide a complete travel plan.
        
        Args:
            state: Current agent state
            
        Returns:
            True if we have enough information, False otherwise
        """
        required_fields = ["destinations", "budget"]
        optional_fields = ["travel_dates", "preferences"]
        
        # Check required fields
        for field in required_fields:
            if not state.get(field):
                return False
        
        # Check if we have at least some itinerary data
        if state.get("optimized_itinerary"):
            return True
        
        # Check if we've used multiple tools and have substantial data
        tools_used = len([msg for msg in state["messages"] if hasattr(msg, 'tool_calls') and msg.tool_calls])
        if tools_used >= 3 and state.get("budget_breakdown") and state.get("attraction_data"):
            return True
        
        return False
    
    def process_travel_request(self, user_input: str, 
                             destinations: List[str] = None,
                             budget: float = None,
                             travel_dates: Dict[str, str] = None,
                             preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process a travel planning request through the agent.
        
        Args:
            user_input: Natural language travel request
            destinations: List of destination names
            budget: Total travel budget
            travel_dates: Dictionary with start_date and end_date
            preferences: User preferences (interests, travel_style, etc.)
            
        Returns:
            Dictionary with complete travel optimization results
        """
        # Initialize state with user input
        initial_state = AgentState(
            messages=[HumanMessage(content=user_input)],
            destinations=destinations or [],
            budget=budget or 0,
            travel_dates=travel_dates or {},
            preferences=preferences or {},
            current_itinerary={},
            optimized_itinerary={},
            weather_data={},
            attraction_data={},
            budget_breakdown={},
            constraints=[],
            current_step="initial",
            error_messages=[]
        )
        
        try:
            # Execute the LangGraph
            final_state = self.graph.invoke(initial_state)
            
            # Process and format the final response
            return self._format_final_response(final_state)
            
        except Exception as e:
            return self._format_error_response(str(e), initial_state)
    
    def _format_final_response(self, final_state: AgentState) -> Dict[str, Any]:
        """
        Format the final agent response into a structured output.
        
        Args:
            final_state: The final state from LangGraph execution
            
        Returns:
            Structured response with all travel optimization data
        """
        # Extract conversation history
        conversation = [
            {
                "role": "user" if isinstance(msg, HumanMessage) else "assistant",
                "content": msg.content,
                "tool_calls": getattr(msg, 'tool_calls', [])
            }
            for msg in final_state["messages"]
            if hasattr(msg, 'content')
        ]
        
        # Compile comprehensive travel plan
        travel_plan = {
            "destinations": final_state.get("destinations", []),
            "budget_allocation": final_state.get("budget_breakdown", {}),
            "optimized_itinerary": final_state.get("optimized_itinerary", {}),
            "weather_analysis": final_state.get("weather_data", {}),
            "attraction_recommendations": final_state.get("attraction_data", {}),
            "travel_routes": final_state.get("current_itinerary", {}).get("routes", {}),
            "constraints": final_state.get("constraints", []),
            "preferences": final_state.get("preferences", {})
        }
        
        # Generate executive summary
        executive_summary = self._generate_executive_summary(travel_plan)
        
        # Calculate overall optimization score
        optimization_score = self._calculate_optimization_score(travel_plan)
        
        return {
            "success": True,
            "executive_summary": executive_summary,
            "optimization_score": optimization_score,
            "travel_plan": travel_plan,
            "conversation_history": conversation,
            "recommendations": self._generate_final_recommendations(travel_plan),
            "next_steps": self._suggest_next_steps(travel_plan)
        }
    
    def _format_error_response(self, error: str, state: AgentState) -> Dict[str, Any]:
        """Format an error response when agent processing fails."""
        return {
            "success": False,
            "error": error,
            "partial_data": {
                "destinations": state.get("destinations", []),
                "budget": state.get("budget", 0),
                "preferences": state.get("preferences", {})
            },
            "suggestions": [
                "Check your API keys and internet connection",
                "Verify that all required parameters are provided",
                "Try simplifying your travel request"
            ]
        }
    
    def _generate_executive_summary(self, travel_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Generate an executive summary of the travel optimization results."""
        destinations = travel_plan.get("destinations", [])
        budget = travel_plan.get("budget_allocation", {})
        itinerary = travel_plan.get("optimized_itinerary", {})
        
        total_budget = sum(budget.values()) if budget else 0
        duration = len(itinerary.get("itinerary", [])) if itinerary else 0
        
        return {
            "trip_overview": f"{len(destinations)}-destination {duration}-day trip",
            "total_budget": total_budget,
            "destinations_covered": destinations,
            "key_highlights": self._extract_key_highlights(travel_plan),
            "potential_savings": self._estimate_potential_savings(travel_plan)
        }
    
    def _extract_key_highlights(self, travel_plan: Dict[str, Any]) -> List[str]:
        """Extract key highlights from the travel plan."""
        highlights = []
        
        budget_allocation = travel_plan.get("budget_allocation", {})
        if len(budget_allocation) > 1:
            highlights.append("Multi-destination budget optimization")
        
        weather_data = travel_plan.get("weather_analysis", {})
        if weather_data:
            highlights.append("Weather-aware itinerary planning")
        
        attractions = travel_plan.get("attraction_recommendations", {})
        if attractions:
            highlights.append("Interest-based attraction recommendations")
        
        routes = travel_plan.get("travel_routes", {})
        if len(routes) > 1:
            highlights.append("Optimized inter-city travel routes")
        
        return highlights
    
    def _estimate_potential_savings(self, travel_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate potential savings from the optimization."""
        # This is a simplified calculation - in reality, you'd compare against baseline
        budget = travel_plan.get("budget_allocation", {})
        total_budget = sum(budget.values())
        
        # Assume 15% savings from optimization (this would be calculated based on actual data)
        estimated_savings = total_budget * 0.15
        
        return {
            "estimated_savings": round(estimated_savings, 2),
            "savings_percentage": 15,
            "savings_sources": [
                "Optimal budget allocation",
                "Efficient route planning",
                "Cost-effective attraction selection"
            ]
        }
    
    def _calculate_optimization_score(self, travel_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate an overall optimization score for the travel plan."""
        score = 0
        max_score = 100
        factors = []
        
        # Budget optimization (30 points)
        budget = travel_plan.get("budget_allocation", {})
        if len(budget) > 1:
            # Multiple destinations with allocated budget
            score += 25
            factors.append("Multi-destination budget allocation: +25")
        
        # Weather consideration (20 points)
        weather = travel_plan.get("weather_analysis", {})
        if weather:
            score += 15
            factors.append("Weather-aware planning: +15")
        
        # Attraction matching (20 points)
        attractions = travel_plan.get("attraction_recommendations", {})
        if attractions:
            score += 15
            factors.append("Interest-based attractions: +15")
        
        # Route optimization (20 points)
        routes = travel_plan.get("travel_routes", {})
        if len(routes) > 1:
            score += 15
            factors.append("Optimized travel routes: +15")
        
        # Complete itinerary (10 points)
        itinerary = travel_plan.get("optimized_itinerary", {})
        if itinerary.get("itinerary"):
            score += 10
            factors.append("Detailed daily itinerary: +10")
        
        # Ensure score doesn't exceed max
        score = min(score, max_score)
        
        return {
            "overall_score": score,
            "score_breakdown": factors,
            "rating": self._get_optimization_rating(score)
        }
    
    def _get_optimization_rating(self, score: int) -> str:
        """Get optimization rating based on score."""
        if score >= 90:
            return "excellent"
        elif score >= 75:
            return "very_good"
        elif score >= 60:
            return "good"
        elif score >= 40:
            return "fair"
        else:
            return "needs_improvement"
    
    def _generate_final_recommendations(self, travel_plan: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate final recommendations based on the complete travel plan."""
        recommendations = []
        
        # Budget recommendations
        budget = travel_plan.get("budget_allocation", {})
        if budget:
            total = sum(budget.values())
            avg_per_dest = total / len(budget) if budget else 0
            
            if any(alloc > avg_per_dest * 1.3 for alloc in budget.values()):
                recommendations.append({
                    "category": "budget",
                    "priority": "high",
                    "message": "Consider reallocating budget from expensive destinations",
                    "suggestion": "Reduce stay in high-cost destinations or find budget accommodations"
                })
        
        # Weather recommendations
        weather = travel_plan.get("weather_analysis", {})
        for location, data in weather.items():
            if not data.get("suitable_for_travel", True):
                recommendations.append({
                    "category": "weather",
                    "priority": "high",
                    "message": f"Unfavorable weather in {location}",
                    "suggestion": "Consider alternative dates or indoor activities"
                })
        
        # General travel recommendations
        recommendations.extend([
            {
                "category": "general",
                "priority": "medium",
                "message": "Book in advance for better prices",
                "suggestion": "Reserve flights and accommodations 4-6 weeks before travel"
            },
            {
                "category": "general",
                "priority": "low",
                "message": "Travel insurance recommendation",
                "suggestion": "Consider comprehensive travel insurance for multi-destination trips"
            }
        ])
        
        return recommendations
    
    def _suggest_next_steps(self, travel_plan: Dict[str, Any]) -> List[str]:
        """Suggest next steps for the user after receiving the travel plan."""
        next_steps = [
            "Review the detailed itinerary and budget breakdown",
            "Check visa requirements for all destinations",
            "Book flights and accommodations based on the optimized schedule",
            "Purchase travel insurance",
            "Share the itinerary with travel companions"
        ]
        
        # Add destination-specific next steps
        destinations = travel_plan.get("destinations", [])
        if any("international" in dest.lower() for dest in destinations):
            next_steps.append("Verify passport validity (6+ months from travel dates)")
        
        if len(destinations) > 2:
            next_steps.append("Confirm baggage allowances for multiple flights")
        
        return next_steps
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Get the current status and capabilities of the agent."""
        return {
            "status": "active",
            "tools_available": len(self.langgraph_tools),
            "llm_model": "gemini-2.0-flash-001",
            "capabilities": [
                "Multi-destination itinerary planning",
                "Budget optimization across destinations",
                "Weather-aware scheduling",
                "Route optimization",
                "Attraction recommendation",
                "AI-powered itinerary generation",
                "Packing and preparation advice"
            ],
            "graph_structure": "StateGraph with conditional tool routing"
        }