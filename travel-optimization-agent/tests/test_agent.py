import pytest
import sys
import os
from unittest.mock import Mock, patch

# Add the parent directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from travel_agent.agents import TravelOptimizationAgent
from travel_agent.state import AgentState

class TestTravelOptimizationAgent:
    """Test cases for TravelOptimizationAgent"""
    
    def setup_method(self):
        """Set up the test with a mocked agent"""
        # Mock the LLM initialization to avoid API calls
        with patch('travel_agent.agents.TravelOptimizationAgent._initialize_llm'):
            with patch('travel_agent.agents.TravelOptimizationAgent._initialize_tools'):
                with patch('travel_agent.agents.TravelOptimizationAgent._create_agent_graph'):
                    self.agent = TravelOptimizationAgent()
                    
                    # Mock the graph
                    self.agent.graph = Mock()
                    self.agent.llm = Mock()
                    self.agent.tools = {
                        'weather': Mock(),
                        'attractions': Mock(),
                        'budget': Mock(),
                        'routing': Mock(),
                        'itinerary_ai': Mock(),
                        'helpers': Mock()
                    }
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        assert self.agent is not None
        assert hasattr(self.agent, 'llm')
        assert hasattr(self.agent, 'tools')
        assert hasattr(self.agent, 'graph')
    
    def test_get_agent_status(self):
        """Test getting agent status"""
        status = self.agent.get_agent_status()
        
        expected_keys = [
            "status", "tools_available", "llm_model", 
            "capabilities", "graph_structure"
        ]
        
        for key in expected_keys:
            assert key in status
        
        assert status["status"] == "active"
        assert isinstance(status["capabilities"], list)
        assert len(status["capabilities"]) > 0
    
    def test_process_travel_request_structure(self):
        """Test travel request processing structure"""
        # Mock the graph invocation
        mock_final_state = AgentState(
            messages=[],
            destinations=["Paris, France"],
            budget=3000,
            travel_dates={},
            preferences={},
            current_itinerary={},
            optimized_itinerary={"destination": "Paris"},
            weather_data={},
            attraction_data={},
            budget_breakdown={"Paris, France": 1500},
            constraints=[],
            current_step="completed",
            error_messages=[]
        )
        
        self.agent.graph.invoke.return_value = mock_final_state
        
        result = self.agent.process_travel_request(
            user_input="Plan a trip to Paris with $3000 budget",
            destinations=["Paris, France"],
            budget=3000
        )
        
        assert "success" in result
        assert "executive_summary" in result
        assert "travel_plan" in result
        assert "conversation_history" in result
        assert "recommendations" in result
        assert "next_steps" in result
        
        if result["success"]:
            assert "optimization_score" in result
    
    def test_format_final_response_structure(self):
        """Test final response formatting structure"""
        sample_state = AgentState(
            messages=[],
            destinations=["Paris, France", "Rome, Italy"],
            budget=5000,
            travel_dates={},
            preferences={"travel_style": "moderate"},
            current_itinerary={},
            optimized_itinerary={
                "destination": "Multiple",
                "itinerary": [{"day": 1, "theme": "Arrival"}]
            },
            weather_data={"Paris, France": {"suitable_for_travel": True}},
            attraction_data={"Paris, France": {"attractions": []}},
            budget_breakdown={"Paris, France": 2500, "Rome, Italy": 2500},
            constraints=[],
            current_step="completed",
            error_messages=[]
        )
        
        result = self.agent._format_final_response(sample_state)
        
        assert result["success"] == True
        assert "Paris, France" in result["travel_plan"]["destinations"]
        assert len(result["travel_plan"]["budget_allocation"]) == 2
        assert result["optimization_score"]["overall_score"] >= 0
    
    def test_generate_executive_summary(self):
        """Test executive summary generation"""
        sample_travel_plan = {
            "destinations": ["Paris, France", "Rome, Italy"],
            "budget_allocation": {"Paris, France": 2500, "Rome, Italy": 2500},
            "optimized_itinerary": {"itinerary": [{"day": 1}, {"day": 2}]},
            "weather_analysis": {"Paris, France": {}},
            "attraction_recommendations": {"Paris, France": {}},
            "travel_routes": {"route1": {}},
            "constraints": [],
            "preferences": {}
        }
        
        summary = self.agent._generate_executive_summary(sample_travel_plan)
        
        assert "trip_overview" in summary
        assert "total_budget" in summary
        assert "destinations_covered" in summary
        assert "key_highlights" in summary
        assert "potential_savings" in summary
        
        assert summary["total_budget"] == 5000
        assert len(summary["destinations_covered"]) == 2
    
    def test_calculate_optimization_score(self):
        """Test optimization score calculation"""
        sample_travel_plan = {
            "destinations": ["Paris, France", "Rome, Italy"],
            "budget_allocation": {"Paris, France": 2500, "Rome, Italy": 2500},
            "optimized_itinerary": {"itinerary": [{"day": 1}]},
            "weather_analysis": {"Paris, France": {}},
            "attraction_recommendations": {"Paris, France": {}},
            "travel_routes": {"route1": {}, "route2": {}},
            "constraints": [],
            "preferences": {}
        }
        
        score = self.agent._calculate_optimization_score(sample_travel_plan)
        
        assert "overall_score" in score
        assert "score_breakdown" in score
        assert "rating" in score
        
        assert 0 <= score["overall_score"] <= 100
        assert isinstance(score["score_breakdown"], list)
        assert score["rating"] in ["excellent", "very_good", "good", "fair", "needs_improvement"]
    
    def test_generate_final_recommendations(self):
        """Test final recommendations generation"""
        sample_travel_plan = {
            "destinations": ["Paris, France"],
            "budget_allocation": {"Paris, France": 5000},
            "optimized_itinerary": {},
            "weather_analysis": {"Paris, France": {"suitable_for_travel": False}},
            "attraction_recommendations": {},
            "travel_routes": {},
            "constraints": [],
            "preferences": {}
        }
        
        recommendations = self.agent._generate_final_recommendations(sample_travel_plan)
        
        assert isinstance(recommendations, list)
        if recommendations:
            for rec in recommendations:
                assert "category" in rec
                assert "priority" in rec
                assert "message" in rec
                assert "suggestion" in rec
    
    def test_suggest_next_steps(self):
        """Test next steps suggestions"""
        sample_travel_plan = {
            "destinations": ["Paris, France", "London, UK"],
            "budget_allocation": {},
            "optimized_itinerary": {},
            "weather_analysis": {},
            "attraction_recommendations": {},
            "travel_routes": {},
            "constraints": [],
            "preferences": {}
        }
        
        next_steps = self.agent._suggest_next_steps(sample_travel_plan)
        
        assert isinstance(next_steps, list)
        assert len(next_steps) > 0
        assert all(isinstance(step, str) for step in next_steps)

    def test_has_sufficient_information(self):
        """Test information sufficiency check"""
        # Test case with insufficient information
        insufficient_state = AgentState(
            messages=[],
            destinations=[],
            budget=0,
            travel_dates={},
            preferences={},
            current_itinerary={},
            optimized_itinerary={},
            weather_data={},
            attraction_data={},
            budget_breakdown={},
            constraints=[],
            current_step="initial",
            error_messages=[]
        )
        
        assert not self.agent._has_sufficient_information(insufficient_state)
        
        # Test case with sufficient information
        sufficient_state = AgentState(
            messages=[],
            destinations=["Paris, France"],
            budget=3000,
            travel_dates={},
            preferences={},
            current_itinerary={},
            optimized_itinerary={"destination": "Paris"},
            weather_data={},
            attraction_data={},
            budget_breakdown={"Paris, France": 1500},
            constraints=[],
            current_step="completed",
            error_messages=[]
        )
        
        assert self.agent._has_sufficient_information(sufficient_state)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])