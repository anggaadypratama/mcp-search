# MCP Server with Keycloak Authentication

A FastMCP-based server providing search tools with optional Keycloak authentication.

## Features

- **Search Tools**: Powered by Tavily API for web search, extraction, and crawling
- **Keycloak Authentication**: Optional JWT-based authentication for secure access
- **MCP Protocol**: Model Context Protocol for AI agent integration

## Installation

### Prerequisites

- Python 3.14+
- Keycloak server (optional, only if using authentication)

### Setup

1. **Clone or navigate to the project directory:**

   ```bash
   cd /Users/anggaadypratama/Development/MCP
   ```

2. **Install dependencies:**

   ```bash
   uv sync
   ```

   Or with pip:

   ```bash
   pip install -e .
   ```

3. **Configure environment variables:**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your configuration:

   ```env
   # Required: Tavily API Key
   TAVILY_API_KEY=your_tavily_api_key

   # Optional: Enable Keycloak Authentication
   AUTH_ENABLED=true
   KEYCLOAK_SERVER_URL=http://localhost:8080
   KEYCLOAK_REALM=your_realm
   KEYCLOAK_CLIENT_ID=your_client_id
   KEYCLOAK_CLIENT_SECRET=your_client_secret
   ```

## Keycloak Setup

### Option 1: Using Existing Keycloak Server

If you already have a Keycloak server:

1. **Create a new realm** (or use existing)
2. **Create a client:**

   - Client ID: Choose a name (e.g., `mcp-server`)
   - Client Protocol: `openid-connect`
   - Access Type: `confidential` (if using client secret) or `public`
   - Valid Redirect URIs: Configure as needed
   - Save and note the client secret (if confidential)

3. **Update `.env`** with your Keycloak details

### Option 2: Running Keycloak Locally with Docker

```bash
# Run Keycloak in development mode
docker run -d \
  --name keycloak \
  -p 8080:8080 \
  -e KEYCLOAK_ADMIN=admin \
  -e KEYCLOAK_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak:latest \
  start-dev

# Access Keycloak admin console at http://localhost:8080
# Login: admin / admin
```

Then follow the steps in Option 1 to create realm and client.

## Running the Server

### Without Authentication (Development)

```bash
# Make sure AUTH_ENABLED=false in .env
python main.py
```

The server will start on `http://localhost:8000` with all endpoints publicly accessible.

### With Authentication (Production)

```bash
# Make sure AUTH_ENABLED=true in .env
python main.py
```

The server will start with authentication enabled. All requests must include a valid Keycloak JWT token.

## Usage

### Getting an Access Token

To use the authenticated API, first obtain a token from Keycloak:

```bash
# For client credentials flow (machine-to-machine)
curl -X POST "http://localhost:8080/realms/YOUR_REALM/protocol/openid-connect/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=YOUR_CLIENT_ID" \
  -d "client_secret=YOUR_CLIENT_SECRET" \
  -d "grant_type=client_credentials"
```

This returns a JSON response with an `access_token`:

```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 300,
  "token_type": "Bearer"
}
```

### Making Authenticated Requests

#### Using the Search Tool

**Without Authentication:**

```bash
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "search__search",
    "arguments": {
      "query": "FastMCP documentation"
    }
  }'
```

**With Authentication:**

```bash
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "search__search",
    "arguments": {
      "query": "FastMCP documentation"
    }
  }'
```

#### Using the Extract Tool

```bash
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "search__extract",
    "arguments": {
      "urls": ["https://example.com", "https://example.org"]
    }
  }'
```

#### Using the Crawl Tool

```bash
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "search__crawl",
    "arguments": {
      "url": "https://example.com",
      "instructions": "Extract all article titles"
    }
  }'
```

## Available Tools

### search\_\_search

Perform a web search using Tavily API.

**Arguments:**

- `query` (string): The search query

### search\_\_extract

Extract content from multiple URLs.

**Arguments:**

- `urls` (array of strings): List of URLs to extract content from

### search\_\_crawl

Crawl a website with optional instructions.

**Arguments:**

- `url` (string): The URL to crawl
- `instructions` (string, optional): Instructions for crawling

## Authentication Details

When authentication is enabled (`AUTH_ENABLED=true`):

- All MCP tool endpoints require a valid JWT token
- Tokens must be included in the `Authorization` header as `Bearer TOKEN`
- Tokens are validated against Keycloak's public key
- Token expiration is enforced
- User information is extracted and logged

### Token Validation

The middleware performs the following validations:

- ✓ Signature verification using Keycloak's RSA public key
- ✓ Token expiration check
- ✓ Token not-before time validation
- ✓ Audience verification (optional)

### Accessing User Information

In your tool implementations, you can access authenticated user information:

```python
from fastmcp import FastMCP

@search_mcp.tool()
def my_tool(request) -> dict:
    # Access user info if authentication is enabled
    if hasattr(request, 'state') and hasattr(request.state, 'user'):
        user_info = request.state.user
        username = user_info['username']
        roles = user_info['roles']

    return {"result": "success"}
```

## Troubleshooting

### Common Issues

**Issue: "Missing required Keycloak configuration"**

- Solution: Ensure all Keycloak environment variables are set when `AUTH_ENABLED=true`

**Issue: "Token has expired"**

- Solution: Request a new access token from Keycloak

**Issue: "Invalid token"**

- Solution: Verify the token is correctly copied and the Keycloak configuration matches

**Issue: "Connection refused to Keycloak"**

- Solution: Ensure Keycloak server is running and accessible at the configured URL

**Issue: Authentication works but tools fail**

- Solution: Check that your Tavily API key is correctly configured

### Debug Logging

The server logs authentication events:

- Token validation attempts
- Authentication failures
- User information extraction
- Public key refresh events

Check the console output for detailed error messages.

## Development

### Project Structure

```
.
├── main.py                 # Application entry point
├── config/
│   └── __init__.py        # Configuration management
├── middleware/
│   ├── __init__.py
│   └── keycloak_auth.py   # Authentication middleware
├── tools/
│   ├── search_tool.py     # Tavily search tools
│   └── telegram_tool.py   # Telegram tools (commented)
├── .env                   # Environment variables (not in git)
├── .env.example          # Environment template
└── pyproject.toml        # Python dependencies
```

### Adding New Tools

Tools automatically inherit the authentication middleware when registered with the MCP server.

## Security Considerations

- **Never commit `.env`** to version control
- Use **strong client secrets** in production
- Enable **HTTPS** for production deployments
- Regularly **rotate client secrets**
- Configure appropriate **token expiration times** in Keycloak
- Implement **role-based access control** if needed

## License

[Your License Here]

## Support

For issues or questions:

- Check the troubleshooting section above
- Review Keycloak documentation: https://www.keycloak.org/docs/latest/
- Review FastMCP documentation: https://github.com/jlowin/fastmcp
