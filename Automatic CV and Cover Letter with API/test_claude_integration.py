"""
Tests for Claude (Anthropic) integration module.
Run with: python test_claude_integration.py
"""

import os
from src.utils.claude_integration import ClaudeIntegration


def test_claude_integration():
    """Test basic functionality of ClaudeIntegration class."""
    
    print("Testing ClaudeIntegration class...")
    
    # Test 1: Initialize with API key
    claude_integration = ClaudeIntegration(api_key="dummy_key_for_testing")
    
    # Test 2: Check if API key is set
    assert claude_integration.is_api_key_set() == True
    print("✓ API key initialization working")
    
    # Test 3: Set a new API key
    claude_integration.set_api_key("new_dummy_key")
    assert claude_integration.api_key == "new_dummy_key"
    print("✓ API key setter working")
    
    # Test 4: Initialize without API key (will check environment variable)
    claude_integration_no_key = ClaudeIntegration()
    # This will be False unless ANTHROPIC_API_KEY is set in environment
    print(f"✓ Environment variable check working (key set: {claude_integration_no_key.is_api_key_set()})")
    
    print("\nAll basic tests passed!")
    print("\nNote: To test actual API calls, set ANTHROPIC_API_KEY environment variable")
    print("Example: export ANTHROPIC_API_KEY='your-api-key-here'")


if __name__ == "__main__":
    test_claude_integration()
