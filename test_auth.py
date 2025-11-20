"""
Simple test script to verify Keycloak authentication middleware
Run this to test token extraction and basic functionality
"""

from middleware.keycloak_auth import extract_bearer_token

def test_bearer_token_extraction():
    """Test Bearer token extraction from Authorization header"""
    
    # Test valid Bearer token
    auth_header = "Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.test.token"
    token = extract_bearer_token(auth_header)
    assert token == "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.test.token", "Failed to extract valid token"
    print("✓ Valid Bearer token extraction works")
    
    # Test missing Authorization header
    token = extract_bearer_token(None)
    assert token is None, "Should return None for missing header"
    print("✓ Missing header handled correctly")
    
    # Test invalid Authorization header (no Bearer prefix)
    auth_header = "Basic username:password"
    token = extract_bearer_token(auth_header)
    assert token is None, "Should return None for non-Bearer auth"
    print("✓ Non-Bearer auth rejected correctly")
    
    # Test malformed Authorization header
    auth_header = "Bearer"
    token = extract_bearer_token(auth_header)
    assert token is None, "Should return None for malformed header"
    print("✓ Malformed header handled correctly")
    
    print("\n✅ All token extraction tests passed!")


if __name__ == "__main__":
    test_bearer_token_extraction()
