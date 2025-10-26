#!/usr/bin/env python3
"""
create_fields_one_by_one.py
Creates custom fields in Coveo index one by one to identify issues.
"""

import json
import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get configuration from environment
ORG_ID = os.environ.get("COVEO_ORG_ID", "").strip()
# Use admin API key for field creation
ADMIN_API_KEY = "xx8373f3c3-caf1-447e-a111-d5130fce000e"

if not ORG_ID:
    raise SystemExit("Please set COVEO_ORG_ID in .env file")

def create_single_field(field_def):
    url = f"https://platform.cloud.coveo.com/rest/organizations/{ORG_ID}/indexes/fields"
    headers = {
        "Authorization": f"Bearer {ADMIN_API_KEY}",
        "Content-Type": "application/json"
    }
    
    print(f"Creating field: {field_def['name']}")
    
    # Make the API request
    response = requests.post(url, headers=headers, json=field_def)
    
    if response.status_code in (200, 201, 202, 204):
        print(f"✅ Field '{field_def['name']}' created successfully!")
        return True
    else:
        print(f"❌ Failed to create field '{field_def['name']}'")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        return False

def main():
    # Read the fields configuration
    with open("fields_to_create.json", "r", encoding="utf-8") as f:
        fields = json.load(f)
    
    print(f"Creating {len(fields)} fields one by one in Coveo organization: {ORG_ID}")
    
    success_count = 0
    failed_fields = []
    
    for field_def in fields:
        if create_single_field(field_def):
            success_count += 1
        else:
            failed_fields.append(field_def['name'])
        print("-" * 50)
    
    print(f"\nSummary:")
    print(f"✅ Successfully created: {success_count} fields")
    print(f"❌ Failed to create: {len(failed_fields)} fields")
    if failed_fields:
        print(f"Failed fields: {', '.join(failed_fields)}")

if __name__ == "__main__":
    main()