import requests
import os
from dotenv import load_dotenv
from getpass import getpass
import json

load_dotenv()

# --- CONFIGURATION ---
SUPABASE_URL = os.getenv("SUPABASE_URL").replace("/biomass_harvest", "")  # Base URL
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")

def authenticate_user():
    """
    Prompts user for credentials and authenticates with Supabase.
    Returns the access token for authenticated requests.
    """
    print("🔐 Supabase Authentication Required (RLS Enabled)")
    print("-" * 50)

    email = input("Email: ")
    password = getpass("Password: ")

    auth_url = f"{SUPABASE_URL}/auth/v1/token?grant_type=password"

    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "email": email,
        "password": password
    }

    print("\n🔄 Authenticating...")

    try:
        response = requests.post(auth_url, headers=headers, json=payload)
        response.raise_for_status()

        auth_data = response.json()
        access_token = auth_data.get("access_token")

        if access_token:
            print("✅ Authentication successful!\n")
            return access_token
        else:
            print("❌ Authentication failed: No access token received")
            return None

    except requests.exceptions.HTTPError as e:
        print(f"❌ Authentication failed: {e}")
        if e.response.status_code == 400:
            print("   Invalid email or password.")
        return None
    except Exception as e:
        print(f"❌ Error during authentication: {e}")
        return None

def fetch_filter_data(access_token):
    """
    Fetches data from the filters.filter table using authenticated access.

    Args:
        access_token: JWT token from Supabase authentication
    """
    filter_url = f"{SUPABASE_URL}/rest/v1/filter"  # Assuming table name is 'filter' in 'filters' schema

    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {access_token}",  # Use user's access token for RLS
        "Content-Type": "application/json"
    }

    print("🛰️ Fetching data from filters.filter table...")

    try:
        response = requests.get(filter_url, headers=headers)
        response.raise_for_status()

        data = response.json()

        if data:
            print(f"✅ Successfully fetched {len(data)} record(s)\n")
            print("=" * 60)
            print("FILTER DATA:")
            print("=" * 60)
            print(json.dumps(data, indent=2))
            return data
        else:
            print("⚠️ No data found in filters.filter table")
            return []

    except requests.exceptions.HTTPError as e:
        print(f"❌ Failed to fetch data: {e}")
        if e.response.status_code == 401:
            print("   Authentication token may have expired or is invalid.")
        elif e.response.status_code == 404:
            print("   Table 'filter' not found. Check table name in Supabase.")
        return None
    except Exception as e:
        print(f"❌ Error fetching data: {e}")
        return None

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    # Step 1: Authenticate
    access_token = authenticate_user()

    if access_token:
        # Step 2: Fetch filter data
        filter_data = fetch_filter_data(access_token)

        if filter_data is not None:
            print(f"\n📊 Total records retrieved: {len(filter_data)}")
    else:
        print("\n⛔ Cannot proceed without authentication.")
