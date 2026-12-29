
from mcp.server.fastmcp import FastMCP
import httpx

mcp = FastMCP("Weather Server")


@mcp.tool()
async def get_weather(city: str) -> str:
    """Get current temperature, humidity and wind speed for a city."""

    async with httpx.AsyncClient(timeout=15) as client:

        # Get city coordinates
        geo_response = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1}
        )
        geo_response.raise_for_status()

        geo_data = geo_response.json()

        if not geo_data.get("results"):
            return f"City {city} not found."

        location = geo_data["results"][0]

        latitude = location["latitude"]
        longitude = location["longitude"]

        # Get weather information
        weather_response = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m"
            }
        )
        weather_response.raise_for_status()

        current = weather_response.json()["current"]

        return (
            f"Weather in {city}:\n"
            f"Temperature: {current['temperature_2m']} °C\n"
            f"Humidity: {current['relative_humidity_2m']}%\n"
            f"Wind speed: {current['wind_speed_10m']} km/h"
        )


if __name__ == "__main__":
    mcp.run(transport="stdio")

