from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

#initialise FastMCP server
mcp = FastMCP("weather")

# Constants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"

async def make_nws_request(url: str) -> dict[str, Any] | None:
    """ Make a request to NWS API with proper error handling """
    headers = {
        "user_agent" : USER_AGENT,
        "Accept" : "application/geo+json"
    }

    async with httpx.AsyncClient() as Client:
        try:
            response =  await Client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()

        except Exception as e:
            print(f"Error {e}")

def format_alert(feature: dict) -> str:
    """ Format an alert feature into a relatable string"""
    props = feature["properties"]
    return f"""
        Event: {props.get('event','Unknown')}
        Area: {props.get('areaDesc', 'Unknown')}
        Severity: {props.get('severity', 'Unknown')}
        Description: {props.get('description', 'No description available')}
        Instruction: {props.get('instruction', 'No specific instruction provided')}
        """
@mcp.tool()
async def get_alerts(state: str) -> str:
    """ get weather alerts for a US state
    
    Args:
        state: Two-letter US state code (e.g. CA, NY)
    """
    url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    data = await make_nws_request(url)

    if not data or "features" not in data:
        return "Unable to fetch alerts or no alerts found"
    if not data["features"]:
        return "no active alerts for this state"

    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)

@mcp.resource("config://app")
def get_config() -> str:
    """ Static configuration data"""
    return "App configuration here"

@mcp.resource("echo://{message}")
def echo_resource(message: str) -> str:
    """Echo a message as resurce"""
    return f"Resource echo: {message}"