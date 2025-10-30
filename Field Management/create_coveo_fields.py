#!/usr/bin/env python3
"""
create_coveo_fields.py
Creates custom fields in Coveo index using the fields_to_create.json file.

All configuration loaded from .env file:
  COVEO_ORG_ID           -> Organization ID
  COVEO_ADMIN_API_KEY    -> Admin API key for field creation
  COVEO_PLATFORM_URL     -> Platform URL (default: https://platform.cloud.coveo.com)
  FIELDS_CONFIG_FILE     -> Fields configuration file (default: fields_to_create.json)

Requirements:
  pip install requests python-dotenv
"""

import json
import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get configuration from environment
ORG_ID = os.environ.get("COVEO_ORG_ID", "").strip()
ADMIN_API_KEY = os.environ.get("COVEO_ADMIN_API_KEY", "").strip()
PLATFORM_URL = os.environ.get("COVEO_PLATFORM_URL", "https://platform.cloud.coveo.com").strip()
FIELDS_CONFIG_FILE = os.environ.get("FIELDS_CONFIG_FILE", "fields_to_create.json").strip()

if not ORG_ID or not ADMIN_API_KEY:
    raise SystemExit("Please set COVEO_ORG_ID and COVEO_ADMIN_API_KEY in .env file")

def create_fields():
    # Read the fields configuration
    with open(FIELDS_CONFIG_FILE, "r", encoding="utf-8") as f:
        fields = json.load(f)
    
    # Prepare the API request
    url = f"{PLATFORM_URL}/rest/organizations/{ORG_ID}/indexes/fields/batch/create"
    headers = {
        "Authorization": f"Bearer {ADMIN_API_KEY}",
        "Content-Type": "application/json"
    }
    
    print(f"Creating {len(fields)} fields in Coveo organization: {ORG_ID}")
    print(f"API URL: {url}")
    
    # Make the API request
    response = requests.post(url, headers=headers, json=fields)
    
    print(f"Response Status: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    
    if response.status_code in (200, 201, 202):
        print("✅ Fields created successfully!")
        try:
            result = response.json()
            print("Response:", json.dumps(result, indent=2))
        except:
            print("Response body:", response.text)
    else:
        print("❌ Failed to create fields")
        print("Response body:", response.text)
        response.raise_for_status()

if __name__ == "__main__":
    create_fields()