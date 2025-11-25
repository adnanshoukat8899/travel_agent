"""
Travel Optimization Agent Package

A sophisticated AI agent built with LangGraph for multi-destination travel optimization.
Integrates weather forecasting, budget optimization, route planning, and AI itinerary generation.
"""

__version__ = "1.0.0"
__author__ = "Travel AI Team"

from .agents import TravelOptimizationAgent
from .state import AgentState
from .tools import (
    WeatherTool,
    AttractionsTool, 
    BudgetTool,
    RoutingTool,
    AIItineraryTool
)
from .utils.helpers import TravelHelpers

__all__ = [
    "TravelOptimizationAgent",
    "AgentState", 
    "WeatherTool",
    "AttractionsTool",
    "BudgetTool",
    "RoutingTool",
    "AIItineraryTool",
    "TravelHelpers"
]