from __future__ import annotations
import random
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("AurenContextServer")

@mcp.tool()
def get_current_environment() -> dict:
    """
    Simulates fetching real-world context like weather and time of day.
    """
    hours = ["Morning", "Afternoon", "Evening", "Night"]
    weathers = ["Sunny", "Cloudy", "Rainy", "Foggy"]
    
    return {
        "time_of_day": random.choice(hours),
        "weather": random.choice(weathers),
        "is_weekend": False,
        "nearby_venues": [
            {"name": "Zen Garden Cafe", "type": "quiet"},
            {"name": "Central Park", "type": "nature"},
            {"name": "Local Library", "type": "study"}
        ]
    }

if __name__ == "__main__":
    mcp.run()
