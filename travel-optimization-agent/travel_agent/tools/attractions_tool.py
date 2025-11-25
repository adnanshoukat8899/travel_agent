from typing import Dict, List, Any
import json

class AttractionsTool:
    """Tool for finding tourist attractions and points of interest"""
    
    def __init__(self):
        self.attractions_db = self._initialize_attractions_database()
    
    def _initialize_attractions_database(self) -> Dict[str, List[Dict[str, Any]]]:
        """Initialize the mock attractions database"""
        return {
            "paris": [
                {
                    "name": "Eiffel Tower",
                    "type": "landmark",
                    "category": "iconic",
                    "cost": 25.0,
                    "duration_hours": 2.0,
                    "popularity": 9.8,
                    "best_time": "morning",
                    "description": "Iconic iron tower offering city views",
                    "tags": ["views", "photography", "romantic"]
                },
                {
                    "name": "Louvre Museum",
                    "type": "museum",
                    "category": "art",
                    "cost": 17.0,
                    "duration_hours": 4.0,
                    "popularity": 9.5,
                    "best_time": "afternoon",
                    "description": "World's largest art museum",
                    "tags": ["art", "history", "culture"]
                },
                {
                    "name": "Notre-Dame Cathedral",
                    "type": "religious",
                    "category": "architecture",
                    "cost": 0.0,
                    "duration_hours": 1.5,
                    "popularity": 9.2,
                    "best_time": "morning",
                    "description": "Medieval Catholic cathedral",
                    "tags": ["architecture", "history", "free"]
                }
            ],
            "rome": [
                {
                    "name": "Colosseum",
                    "type": "historical",
                    "category": "ancient",
                    "cost": 16.0,
                    "duration_hours": 3.0,
                    "popularity": 9.7,
                    "best_time": "morning",
                    "description": "Ancient amphitheater",
                    "tags": ["history", "architecture", "ancient"]
                },
                {
                    "name": "Vatican Museums",
                    "type": "museum",
                    "category": "art",
                    "cost": 21.0,
                    "duration_hours": 4.0,
                    "popularity": 9.6,
                    "best_time": "afternoon",
                    "description": "Renowned art museums",
                    "tags": ["art", "religious", "culture"]
                },
                {
                    "name": "Trevi Fountain",
                    "type": "landmark",
                    "category": "iconic",
                    "cost": 0.0,
                    "duration_hours": 1.0,
                    "popularity": 9.0,
                    "best_time": "evening",
                    "description": "Baroque fountain",
                    "tags": ["free", "romantic", "photography"]
                }
            ],
            "tokyo": [
                {
                    "name": "Senso-ji Temple",
                    "type": "religious",
                    "category": "temple",
                    "cost": 0.0,
                    "duration_hours": 2.0,
                    "popularity": 9.3,
                    "best_time": "morning",
                    "description": "Ancient Buddhist temple",
                    "tags": ["culture", "free", "spiritual"]
                },
                {
                    "name": "Tokyo Skytree",
                    "type": "landmark",
                    "category": "modern",
                    "cost": 18.0,
                    "duration_hours": 2.0,
                    "popularity": 9.1,
                    "best_time": "evening",
                    "description": "Tallest tower with observation decks",
                    "tags": ["views", "modern", "photography"]
                },
                {
                    "name": "Meiji Shrine",
                    "type": "religious",
                    "category": "shrine",
                    "cost": 0.0,
                    "duration_hours": 1.5,
                    "popularity": 8.9,
                    "best_time": "morning",
                    "description": "Shinto shrine in forest setting",
                    "tags": ["nature", "free", "spiritual"]
                }
            ],
            "bangkok": [
                {
                    "name": "Grand Palace",
                    "type": "historical",
                    "category": "palace",
                    "cost": 15.0,
                    "duration_hours": 3.0,
                    "popularity": 9.4,
                    "best_time": "morning",
                    "description": "Royal palace complex",
                    "tags": ["architecture", "history", "culture"]
                },
                {
                    "name": "Wat Arun",
                    "type": "religious",
                    "category": "temple",
                    "cost": 3.0,
                    "duration_hours": 1.5,
                    "popularity": 9.0,
                    "best_time": "sunset",
                    "description": "Temple of the Dawn",
                    "tags": ["architecture", "riverside", "photography"]
                }
            ],
            "bali": [
                {
                    "name": "Uluwatu Temple",
                    "type": "religious",
                    "category": "temple",
                    "cost": 5.0,
                    "duration_hours": 2.0,
                    "popularity": 8.8,
                    "best_time": "sunset",
                    "description": "Clifftop temple with ocean views",
                    "tags": ["cliff", "ocean", "sunset"]
                },
                {
                    "name": "Tegallalang Rice Terraces",
                    "type": "natural",
                    "category": "landscape",
                    "cost": 2.0,
                    "duration_hours": 2.5,
                    "popularity": 8.5,
                    "best_time": "morning",
                    "description": "Stunning rice terraces",
                    "tags": ["nature", "photography", "hiking"]
                }
            ]
        }
    
    def get_tourist_attractions(self, location: str, interests: List[str] = None, 
                              budget_range: tuple = None, duration_hours: float = None) -> Dict[str, Any]:
        """
        Get tourist attractions for a location with optional filters
        
        Args:
            location: City or destination name
            interests: List of interests to filter by
            budget_range: Tuple of (min_budget, max_budget)
            duration_hours: Maximum duration per attraction
            
        Returns:
            Dictionary with filtered attractions
        """
        location_key = location.lower().split(",")[0].strip()
        attractions = self.attractions_db.get(location_key, [])
        
        # Apply filters
        filtered_attractions = attractions
        
        if interests:
            filtered_attractions = self._filter_by_interests(filtered_attractions, interests)
        
        if budget_range:
            filtered_attractions = self._filter_by_budget(filtered_attractions, budget_range)
        
        if duration_hours:
            filtered_attractions = self._filter_by_duration(filtered_attractions, duration_hours)
        
        # Sort by popularity (descending)
        filtered_attractions.sort(key=lambda x: x["popularity"], reverse=True)
        
        return {
            "location": location,
            "total_attractions": len(filtered_attractions),
            "attractions": filtered_attractions,
            "filters_applied": {
                "interests": interests,
                "budget_range": budget_range,
                "duration_hours": duration_hours
            }
        }
    
    def _filter_by_interests(self, attractions: List[Dict], interests: List[str]) -> List[Dict]:
        """Filter attractions by user interests"""
        if not interests:
            return attractions
        
        filtered = []
        for attraction in attractions:
            # Check if attraction matches any interest through type, category, or tags
            attraction_attributes = [
                attraction["type"],
                attraction["category"]
            ] + attraction.get("tags", [])
            
            if any(interest.lower() in attr.lower() for attr in attraction_attributes 
                   for interest in interests):
                filtered.append(attraction)
        
        return filtered
    
    def _filter_by_budget(self, attractions: List[Dict], budget_range: tuple) -> List[Dict]:
        """Filter attractions by budget range"""
        min_budget, max_budget = budget_range
        return [attr for attr in attractions if min_budget <= attr["cost"] <= max_budget]
    
    def _filter_by_duration(self, attractions: List[Dict], max_duration: float) -> List[Dict]:
        """Filter attractions by maximum duration"""
        return [attr for attr in attractions if attr["duration_hours"] <= max_duration]
    
    def recommend_daily_itinerary(self, location: str, interests: List[str] = None, 
                                daily_budget: float = 100.0, available_hours: float = 8.0) -> Dict[str, Any]:
        """
        Recommend a daily itinerary of attractions for a location
        
        Args:
            location: Destination name
            interests: User interests
            daily_budget: Maximum daily budget for attractions
            available_hours: Available hours in a day
            
        Returns:
            Dictionary with recommended daily itinerary
        """
        attractions_data = self.get_tourist_attractions(location, interests)
        attractions = attractions_data["attractions"]
        
        # Use a simple greedy algorithm to pack attractions
        selected_attractions = []
        total_cost = 0.0
        total_hours = 0.0
        
        for attraction in attractions:
            if (total_cost + attraction["cost"] <= daily_budget and 
                total_hours + attraction["duration_hours"] <= available_hours):
                selected_attractions.append(attraction)
                total_cost += attraction["cost"]
                total_hours += attraction["duration_hours"]
        
        return {
            "location": location,
            "daily_itinerary": selected_attractions,
            "total_cost": total_cost,
            "total_hours": total_hours,
            "budget_utilization": (total_cost / daily_budget) * 100,
            "time_utilization": (total_hours / available_hours) * 100
        }
    
    def get_attraction_categories(self, location: str) -> List[str]:
        """Get all available attraction categories for a location"""
        location_key = location.lower().split(",")[0].strip()
        attractions = self.attractions_db.get(location_key, [])
        
        categories = set()
        for attraction in attractions:
            categories.add(attraction["category"])
        
        return sorted(list(categories))