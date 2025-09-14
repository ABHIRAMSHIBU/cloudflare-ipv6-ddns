#!/usr/bin/env python3
"""Helper script to get Cloudflare Zone ID and Record ID."""

import requests
import sys
import json
import os
from typing import Optional, List, Dict
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_zone_id(api_key: str, domain: str) -> Optional[str]:
    """Get Zone ID for a domain."""
    url = "https://api.cloudflare.com/client/v4/zones"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, params={"name": domain})
        response.raise_for_status()
        
        data = response.json()
        if data.get("success") and data.get("result"):
            zone = data["result"][0]
            return zone["id"]
        return None
    except Exception as e:
        print(f"Error getting Zone ID: {e}")
        return None

def get_dns_records(api_key: str, zone_id: str, record_type: str = "AAAA") -> List[Dict]:
    """Get DNS records for a zone."""
    url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers, params={"type": record_type})
        response.raise_for_status()
        
        data = response.json()
        if data.get("success"):
            return data.get("result", [])
        return []
    except Exception as e:
        print(f"Error getting DNS records: {e}")
        return []

def main():
    """Main function to get Cloudflare information."""
    print("Cloudflare Zone ID and Record ID Helper")
    print("=" * 50)
    
    # Try to get values from .env file first
    api_key = os.getenv("CLOUDFLARE_API_KEY")
    domain = os.getenv("DOMAIN")
    subdomain = os.getenv("SUBDOMAIN", "placebo")
    
    if api_key and domain:
        print(f"✅ Found configuration in .env file:")
        print(f"   Domain: {domain}")
        print(f"   Subdomain: {subdomain}")
        print(f"   API Key: {api_key[:8]}...")
        
        use_existing = input("\nUse these values? (y/n): ").strip().lower()
        if use_existing not in ['y', 'yes']:
            api_key = None
            domain = None
            subdomain = "placebo"
    
    # Get API key if not from .env
    if not api_key:
        api_key = input("Enter your Cloudflare API key: ").strip()
        if not api_key:
            print("API key is required!")
            sys.exit(1)
    
    # Get domain if not from .env
    if not domain:
        domain = input("Enter your domain (e.g., example.com): ").strip()
        if not domain:
            print("Domain is required!")
            sys.exit(1)
    
    print(f"\nLooking up Zone ID for {domain}...")
    
    # Get Zone ID
    zone_id = get_zone_id(api_key, domain)
    if not zone_id:
        print(f"❌ Could not find Zone ID for {domain}")
        print("Please check:")
        print("1. Your API key is correct")
        print("2. The domain is managed by Cloudflare")
        print("3. Your API key has permission to read zones")
        sys.exit(1)
    
    print(f"✅ Zone ID: {zone_id}")
    
    # Get DNS records
    print(f"\nLooking up AAAA records for {domain}...")
    records = get_dns_records(api_key, zone_id, "AAAA")
    
    # Filter records to match the full domain we're looking for
    if subdomain == "@":
        target_domain = domain
    else:
        target_domain = f"{subdomain}.{domain}"
    
    # Filter records that match our target domain
    matching_records = [r for r in records if r['name'] == target_domain]
    
    if not matching_records:
        print(f"❌ No AAAA record found for {target_domain}")
        print(f"Available AAAA records:")
        for record in records:
            print(f"  - {record['name']}")
        print(f"\nYou may need to create an AAAA record for {target_domain} first in the Cloudflare dashboard")
        sys.exit(1)
    
    print(f"✅ Found {len(matching_records)} AAAA record(s) for {target_domain}:")
    print()
    
    for i, record in enumerate(matching_records, 1):
        print(f"{i}. Name: {record['name']}")
        print(f"   ID: {record['id']}")
        print(f"   Content: {record['content']}")
        print(f"   TTL: {record['ttl']}")
        print(f"   Proxied: {record.get('proxied', False)}")
        print()
    
    # Ask which record to use
    if len(matching_records) == 1:
        selected_record = matching_records[0]
        print(f"Using the only matching AAAA record: {selected_record['name']}")
    else:
        while True:
            try:
                choice = int(input(f"Select record (1-{len(matching_records)}): ")) - 1
                if 0 <= choice < len(matching_records):
                    selected_record = matching_records[choice]
                    break
                else:
                    print("Invalid choice!")
            except ValueError:
                print("Please enter a number!")
    
    # Get subdomain if not from .env
    if not subdomain or subdomain == "subdomain":
        new_subdomain = input(f"Enter subdomain (e.g., subdomain) [current: {subdomain}]: ").strip()
        if new_subdomain:
            subdomain = new_subdomain
    
    # Handle @ symbol for root domain
    if subdomain == "@":
        full_domain = domain
    else:
        full_domain = f"{subdomain}.{domain}"
    
    print(f"\n" + "=" * 50)
    print("Configuration for your .env file:")
    print("=" * 50)
    print(f"CLOUDFLARE_API_KEY={api_key}")
    print(f"CLOUDFLARE_ZONE_ID={zone_id}")
    print(f"CLOUDFLARE_RECORD_ID={selected_record['id']}")
    print(f"SUBDOMAIN={subdomain}")
    print(f"DOMAIN={domain}")
    print(f"CHECK_INTERVAL=60")
    print(f"LOG_LEVEL=INFO")
    print("=" * 50)
    
    # Ask if they want to create the .env file
    create_file = input("\nCreate .env file with these values? (y/n): ").strip().lower()
    if create_file in ['y', 'yes']:
        env_content = f"""# Cloudflare API Configuration
CLOUDFLARE_API_KEY={api_key}
CLOUDFLARE_ZONE_ID={zone_id}
CLOUDFLARE_RECORD_ID={selected_record['id']}

# DNS Configuration
SUBDOMAIN={subdomain}
DOMAIN={domain}

# Application Configuration
CHECK_INTERVAL=60
LOG_LEVEL=INFO
"""
        
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("✅ .env file created successfully!")
        print("You can now run: python -m src.main --once")
    else:
        print("Configuration values printed above. Copy them to your .env file.")

if __name__ == "__main__":
    main()
