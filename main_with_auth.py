import logging
from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import JWTVerifier
from config import Config, configs
from tavily import TavilyClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Auth Provider if enabled
auth_provider = None
if configs.AUTH_ENABLED:
    jwks_uri = f"{configs.KEYCLOAK_SERVER_URL}/realms/{configs.KEYCLOAK_REALM}/protocol/openid-connect/certs"
    auth_provider = JWTVerifier(
        jwks_uri=jwks_uri,
        issuer=f"{configs.KEYCLOAK_SERVER_URL}/realms/{configs.KEYCLOAK_REALM}",
    )
    logger.info(f"Authentication enabled with JWKS URI: {jwks_uri}")
else:
    logger.warning("Authentication is DISABLED")

# Create MCP server with auth
mcp = FastMCP("Search Agent", auth=auth_provider)

# Initialize Tavily client
tavily = TavilyClient(api_key=Config.TAVILY_API_KEY)

# Define tools
@mcp.tool()
def search(query: str) -> dict:
    """Perform a search using the Tavily API
    
    Args:
        query (str): The search query
    """
    return tavily.search(query=query)
    
@mcp.tool()
def extract(urls: list[str]) -> dict:
    """Perform an extraction from a list of URLs using the Tavily API
    
    Args:
        urls (list[str]): List of URLs to extract data from
    """
    return tavily.extract(urls=urls)
    
@mcp.tool()
def crawl(url: str, instructions: str = None) -> dict:
    """Perform a search to crawl a website using the Tavily API with optional instructions
        
    Args:
        url (str): The URL to crawl
        instructions (str, optional): Instructions for crawling. Defaults to None.
    """
    return tavily.extract(urls=url, instructions=instructions)

if __name__ == "__main__":
    mcp.run(transport="http")
