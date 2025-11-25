from typing import TypedDict, List, Dict, Any, Annotated
from langgraph.graph import add_messages

class AgentState(TypedDict):
    """State definition for the travel optimization agent"""
    messages: Annotated[List[Any], add_messages]
    destinations: List[str]
    budget: float
    travel_dates: Dict[str, str]
    preferences: Dict[str, Any]
    current_itinerary: Dict[str, Any]
    optimized_itinerary: Dict[str, Any]
    weather_data: Dict[str, Any]
    attraction_data: Dict[str, Any]
    budget_breakdown: Dict[str, float]
    constraints: List[str]
    current_step: str
    error_messages: List[str]