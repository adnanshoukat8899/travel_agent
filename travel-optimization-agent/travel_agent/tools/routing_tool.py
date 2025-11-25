from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta
import math

class RoutingTool:
    """Tool for calculating optimal travel routes between multiple destinations"""
    
    def __init__(self):
        self.transport_modes = self._initialize_transport_modes()
        self.distance_matrix = self._initialize_distance_matrix()
    
    def _initialize_transport_modes(self) -> Dict[str, Dict[str, Any]]:
        """Initialize transport mode characteristics"""
        return {
            "flight": {
                "speed_kmh": 800,
                "cost_per_km": 0.15,
                "base_cost": 50,
                "checkin_hours": 2,
                "suitable_for": "long_distance",
                "comfort": "medium",
                "environmental_impact": "high"
            },
            "train": {
                "speed_kmh": 120,
                "cost_per_km": 0.08,
                "base_cost": 20,
                "checkin_hours": 0.5,
                "suitable_for": "medium_distance",
                "comfort": "high",
                "environmental_impact": "low"
            },
            "bus": {
                "speed_kmh": 80,
                "cost_per_km": 0.05,
                "base_cost": 10,
                "checkin_hours": 0.25,
                "suitable_for": "short_medium_distance",
                "comfort": "low",
                "environmental_impact": "medium"
            },
            "car": {
                "speed_kmh": 100,
                "cost_per_km": 0.12,
                "base_cost": 0,
                "checkin_hours": 0,
                "suitable_for": "flexible_travel",
                "comfort": "high",
                "environmental_impact": "high"
            }
        }
    
    def _initialize_distance_matrix(self) -> Dict[Tuple[str, str], float]:
        """Initialize distances between major cities (in kilometers)"""
        cities = ["paris", "rome", "london", "berlin", "amsterdam", "barcelona", 
                 "tokyo", "bangkok", "bali", "sydney", "new york", "dubai"]
        
        # Mock distance matrix (real implementation would use Google Maps API)
        distances = {}
        
        # European distances
        distances[("paris", "london")] = 344
        distances[("paris", "rome")] = 1106
        distances[("paris", "berlin")] = 878
        distances[("paris", "amsterdam")] = 431
        distances[("paris", "barcelona")] = 831
        
        distances[("rome", "london")] = 1432
        distances[("rome", "berlin")] = 1184
        distances[("rome", "amsterdam")] = 1299
        distances[("rome", "barcelona")] = 856
        
        distances[("london", "berlin")] = 933
        distances[("london", "amsterdam")] = 357
        distances[("london", "barcelona")] = 1135
        
        # Intercontinental distances
        distances[("paris", "tokyo")] = 9716
        distances[("paris", "bangkok")] = 9535
        distances[("paris", "new york")] = 5836
        
        distances[("tokyo", "bangkok")] = 4608
        distances[("tokyo", "bali")] = 5712
        distances[("tokyo", "sydney")] = 7832
        
        distances[("bangkok", "bali")] = 3105
        distances[("bangkok", "sydney")] = 7508
        
        # Make symmetric
        for (city1, city2), distance in list(distances.items()):
            distances[(city2, city1)] = distance
            
        return distances
    
    def calculate_travel_routes(self, destinations: List[str], start_date: str, 
                              preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Calculate optimal travel routes between multiple destinations
        
        Args:
            destinations: List of destination names
            start_date: Start date in YYYY-MM-DD format
            preferences: User preferences including transport preferences
            
        Returns:
            Dictionary with optimized routes and travel plan
        """
        if len(destinations) < 2:
            return {"error": "At least 2 destinations required for routing"}
        
        # Optimize destination sequence
        optimal_sequence = self._optimize_route_sequence(destinations)
        
        # Calculate routes between consecutive destinations
        routes = {}
        current_date = datetime.strptime(start_date, "%Y-%m-%d")
        total_travel_cost = 0
        total_travel_time = 0
        
        for i in range(len(optimal_sequence) - 1):
            from_city = optimal_sequence[i]
            to_city = optimal_sequence[i + 1]
            
            route_key = f"{from_city}_{to_city}"
            
            # Calculate route details
            route_details = self._calculate_route_details(from_city, to_city, preferences)
            
            # Add date information
            route_details["travel_date"] = current_date.strftime("%Y-%m-%d")
            route_details["departure_city"] = from_city
            route_details["arrival_city"] = to_city
            
            routes[route_key] = route_details
            
            # Update totals
            total_travel_cost += route_details["cost"]
            total_travel_time += route_details["total_hours"]
            
            # Move to next travel date
            current_date += timedelta(days=1)
        
        return {
            "optimal_sequence": optimal_sequence,
            "routes": routes,
            "total_travel_cost": round(total_travel_cost, 2),
            "total_travel_time": round(total_travel_time, 2),
            "total_travel_days": len(destinations) - 1,
            "recommendations": self._generate_route_recommendations(routes, preferences)
        }
    
    def _optimize_route_sequence(self, destinations: List[str]) -> List[str]:
        """
        Optimize destination sequence for minimal travel distance
        Uses nearest neighbor algorithm for simplicity
        """
        if len(destinations) <= 2:
            return destinations
        
        # Extract city keys
        city_keys = [self._get_city_key(dest) for dest in destinations]
        
        # Start with first city
        unvisited = city_keys[1:]
        current_city = city_keys[0]
        route = [current_city]
        
        while unvisited:
            # Find nearest unvisited city
            nearest_city = min(unvisited, 
                             key=lambda city: self._get_distance(current_city, city))
            
            route.append(nearest_city)
            unvisited.remove(nearest_city)
            current_city = nearest_city
        
        # Convert back to original destination names
        original_route = []
        for city_key in route:
            for dest in destinations:
                if self._get_city_key(dest) == city_key:
                    original_route.append(dest)
                    break
        
        return original_route
    
    def _get_city_key(self, destination: str) -> str:
        """Extract city key from destination string"""
        return destination.lower().split(",")[0].strip()
    
    def _get_distance(self, city1: str, city2: str) -> float:
        """Get distance between two cities"""
        key = (city1, city2)
        if key in self.distance_matrix:
            return self.distance_matrix[key]
        
        # Default distance for unknown city pairs
        return 1000  # km
    
    def _calculate_route_details(self, from_city: str, to_city: str, 
                               preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """Calculate detailed route information between two cities"""
        distance = self._get_distance(self._get_city_key(from_city), self._get_city_key(to_city))
        
        # Determine best transport mode
        recommended_mode = self._recommend_transport_mode(distance, preferences)
        mode_details = self.transport_modes[recommended_mode]
        
        # Calculate travel time
        travel_time = distance / mode_details["speed_kmh"]
        total_hours = travel_time + mode_details["checkin_hours"]
        
        # Calculate cost
        cost = mode_details["base_cost"] + (distance * mode_details["cost_per_km"])
        
        return {
            "from_city": from_city,
            "to_city": to_city,
            "distance_km": round(distance, 2),
            "recommended_transport": recommended_mode,
            "travel_time_hours": round(travel_time, 2),
            "checkin_hours": mode_details["checkin_hours"],
            "total_hours": round(total_hours, 2),
            "cost": round(cost, 2),
            "comfort": mode_details["comfort"],
            "environmental_impact": mode_details["environmental_impact"],
            "alternative_modes": self._get_alternative_modes(distance, recommended_mode)
        }
    
    def _recommend_transport_mode(self, distance: float, preferences: Dict[str, Any] = None) -> str:
        """Recommend optimal transport mode based on distance and preferences"""
        if preferences and "preferred_transport" in preferences:
            preferred = preferences["preferred_transport"]
            if preferred in self.transport_modes:
                return preferred
        
        # Auto-select based on distance
        if distance > 2000:
            return "flight"
        elif distance > 500:
            return "flight"  # For international travel, default to flight
        elif distance > 200:
            return "train"
        elif distance > 50:
            return "bus"
        else:
            return "car"
    
    def _get_alternative_modes(self, distance: float, primary_mode: str) -> List[Dict[str, Any]]:
        """Get alternative transport modes with comparisons"""
        alternatives = []
        
        for mode, details in self.transport_modes.items():
            if mode != primary_mode:
                # Check if mode is suitable for this distance
                if ((distance <= 1000 and mode != "flight") or 
                    (distance > 1000 and mode == "flight")):
                    
                    travel_time = distance / details["speed_kmh"]
                    total_hours = travel_time + details["checkin_hours"]
                    cost = details["base_cost"] + (distance * details["cost_per_km"])
                    
                    alternatives.append({
                        "mode": mode,
                        "travel_time_hours": round(travel_time, 2),
                        "total_hours": round(total_hours, 2),
                        "cost": round(cost, 2),
                        "comfort": details["comfort"],
                        "environmental_impact": details["environmental_impact"]
                    })
        
        return alternatives
    
    def _generate_route_recommendations(self, routes: Dict[str, Any], 
                                      preferences: Dict[str, Any] = None) -> List[str]:
        """Generate travel recommendations based on calculated routes"""
        recommendations = []
        total_cost = sum(route["cost"] for route in routes.values())
        
        # Cost-related recommendations
        if total_cost > 1000:
            recommendations.append("Consider budget airlines or alternative routes to reduce travel costs")
        elif total_cost < 300:
            recommendations.append("Travel costs are well optimized for your itinerary")
        
        # Comfort recommendations
        uncomfortable_routes = [route for route in routes.values() if route["comfort"] == "low"]
        if uncomfortable_routes:
            recommendations.append("Consider upgrading transport for long bus journeys for better comfort")
        
        # Environmental recommendations
        high_impact_routes = [route for route in routes.values() if route["environmental_impact"] == "high"]
        if len(high_impact_routes) > 2:
            recommendations.append("Consider train travel for shorter distances to reduce environmental impact")
        
        # General recommendations
        recommendations.extend([
            "Book transportation in advance for better prices",
            "Check baggage allowances for different transport modes",
            "Allow extra time for international connections"
        ])
        
        return recommendations
    
    def calculate_multi_city_options(self, destinations: List[str], start_date: str,
                                   budget_constraint: float = None) -> Dict[str, Any]:
        """
        Calculate multiple routing options with different optimization criteria
        
        Args:
            destinations: List of destinations
            start_date: Start date
            budget_constraint: Optional budget constraint
            
        Returns:
            Dictionary with multiple routing options
        """
        options = {}
        
        # Option 1: Fastest route (prioritize speed)
        fast_prefs = {"preferred_transport": "flight"}
        options["fastest"] = self.calculate_travel_routes(destinations, start_date, fast_prefs)
        
        # Option 2: Cheapest route (prioritize cost)
        cheap_prefs = {"preferred_transport": "bus"}
        options["cheapest"] = self.calculate_travel_routes(destinations, start_date, cheap_prefs)
        
        # Option 3: Most comfortable route
        comfort_prefs = {"preferred_transport": "train"}
        options["most_comfortable"] = self.calculate_travel_routes(destinations, start_date, comfort_prefs)
        
        # Option 4: Eco-friendly route
        eco_prefs = {"preferred_transport": "train"}
        options["eco_friendly"] = self.calculate_travel_routes(destinations, start_date, eco_prefs)
        
        # Apply budget constraint if provided
        if budget_constraint:
            options = {k: v for k, v in options.items() 
                      if v["total_travel_cost"] <= budget_constraint}
        
        return {
            "routing_options": options,
            "recommendation": self._recommend_best_option(options, budget_constraint),
            "comparison_metrics": self._compare_routing_options(options)
        }
    
    def _recommend_best_option(self, options: Dict[str, Any], budget_constraint: float = None) -> str:
        """Recommend the best routing option based on multiple factors"""
        if not options:
            return "no_valid_options"
        
        scores = {}
        for option_name, option_data in options.items():
            score = 0
            
            # Cost score (lower is better)
            cost_score = max(0, 100 - (option_data["total_travel_cost"] / 10))
            score += cost_score * 0.4
            
            # Time score (lower is better)
            time_score = max(0, 100 - (option_data["total_travel_time"] * 2))
            score += time_score * 0.4
            
            # Comfort score (qualitative)
            comfort_scores = {"high": 100, "medium": 70, "low": 40}
            avg_comfort = sum(comfort_scores[route["comfort"]] for route in option_data["routes"].values()) / len(option_data["routes"])
            score += avg_comfort * 0.2
            
            scores[option_name] = score
        
        return max(scores.items(), key=lambda x: x[1])[0]
    
    def _compare_routing_options(self, options: Dict[str, Any]) -> Dict[str, List[float]]:
        """Compare routing options across multiple metrics"""
        comparison = {
            "costs": [],
            "times": [],
            "comfort_scores": []
        }
        
        comfort_values = {"high": 3, "medium": 2, "low": 1}
        
        for option_data in options.values():
            comparison["costs"].append(option_data["total_travel_cost"])
            comparison["times"].append(option_data["total_travel_time"])
            
            # Calculate average comfort score
            comfort_score = sum(comfort_values[route["comfort"]] for route in option_data["routes"].values()) / len(option_data["routes"])
            comparison["comfort_scores"].append(comfort_score)
        
        return comparison
    
    def get_transport_guidelines(self, from_city: str, to_city: str) -> Dict[str, Any]:
        """
        Get detailed transport guidelines for a specific route
        
        Args:
            from_city: Departure city
            to_city: Arrival city
            
        Returns:
            Dictionary with transport guidelines
        """
        distance = self._get_distance(self._get_city_key(from_city), self._get_city_key(to_city))
        
        guidelines = {}
        for mode, details in self.transport_modes.items():
            if ((distance <= 1000 and mode != "flight") or 
                (distance > 1000 and mode == "flight")):
                
                travel_time = distance / details["speed_kmh"]
                total_time = travel_time + details["checkin_hours"]
                cost = details["base_cost"] + (distance * details["cost_per_km"])
                
                guidelines[mode] = {
                    "estimated_time_hours": round(total_time, 2),
                    "estimated_cost": round(cost, 2),
                    "booking_advance_days": self._get_booking_advance(mode),
                    "baggage_allowance": self._get_baggage_info(mode),
                    "accessibility": self._get_accessibility_info(mode),
                    "tips": self._get_transport_tips(mode)
                }
        
        return {
            "route": f"{from_city} to {to_city}",
            "distance_km": round(distance, 2),
            "transport_options": guidelines,
            "recommendation": self._recommend_transport_mode(distance)
        }
    
    def _get_booking_advance(self, mode: str) -> int:
        """Get recommended booking advance in days"""
        advances = {
            "flight": 30,
            "train": 14,
            "bus": 7,
            "car": 1
        }
        return advances.get(mode, 7)
    
    def _get_baggage_info(self, mode: str) -> str:
        """Get baggage allowance information"""
        baggage_info = {
            "flight": "Typically 1 carry-on + 1 checked bag (check airline)",
            "train": "Generally generous, multiple bags allowed",
            "bus": "Usually 1-2 pieces in cargo hold",
            "car": "Unlimited (based on vehicle capacity)"
        }
        return baggage_info.get(mode, "Varies by provider")
    
    def _get_accessibility_info(self, mode: str) -> str:
        """Get accessibility information"""
        accessibility = {
            "flight": "Wheelchair assistance available, notify in advance",
            "train": "Generally good accessibility at major stations",
            "bus": "Limited accessibility, check with provider",
            "car": "Fully accessible with appropriate vehicle"
        }
        return accessibility.get(mode, "Check with provider")
    
    def _get_transport_tips(self, mode: str) -> List[str]:
        """Get transport-specific tips"""
        tips = {
            "flight": [
                "Arrive 2-3 hours before international flights",
                "Check visa requirements for your destination",
                "Download boarding pass to your phone"
            ],
            "train": [
                "Arrive 30 minutes before departure",
                "Check platform information on arrival",
                "Reserve seats for long journeys"
            ],
            "bus": [
                "Arrive 15 minutes before departure",
                "Pack snacks and entertainment",
                "Dress in layers for temperature changes"
            ],
            "car": [
                "Check rental insurance coverage",
                "Download offline maps",
                "Know local traffic laws and requirements"
            ]
        }
        return tips.get(mode, [])