#!/usr/bin/env python3
"""Demo script to show the IPv6 DDNS Bot functionality."""

import os
import sys
from src.config import Config
from src.ddns_bot import DDNSBot

def demo():
    """Run a demonstration of the IPv6 DDNS Bot."""
    print("IPv6 DDNS Bot - Demo")
    print("=" * 50)
    
    # Create a demo configuration
    config = Config(
        cloudflare_api_key="demo_key_12345",
        cloudflare_zone_id="demo_zone_67890",
        subdomain="demo",
        domain="example.com",
        check_interval=30,
        log_level="INFO",
        timeout=10
    )
    
    print(f"Configuration: {config}")
    print()
    
    # Create bot instance
    bot = DDNSBot(config)
    
    # Show bot status
    status = bot.get_status()
    print("Bot Status:")
    for key, value in status.items():
        print(f"  {key}: {value}")
    print()
    
    # Test IPv6 detection (without actually making requests)
    print("Testing IPv6 detection...")
    try:
        # This will fail in demo mode, but shows the structure
        ipv6 = bot.ipv6_detector.get_public_ipv6()
        if ipv6:
            print(f"  Detected IPv6: {ipv6}")
        else:
            print("  No IPv6 detected (expected in demo mode)")
    except Exception as e:
        print(f"  IPv6 detection failed (expected in demo mode): {e}")
    
    print()
    print("Demo completed!")
    print()
    print("To use the bot with real Cloudflare credentials:")
    print("1. Copy env.example to .env")
    print("2. Edit .env with your Cloudflare API key and zone ID")
    print("3. Run: python -m src.main --once")

if __name__ == "__main__":
    demo()
