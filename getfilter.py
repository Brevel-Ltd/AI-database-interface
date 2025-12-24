import os
from dotenv import load_dotenv
from supabase import create_client, Client
import json

def main():
    # 1. Load environment variables
    load_dotenv()

    # Get base URL without the table path
    base_url: str = os.getenv("SUPABASE_URL")
    if base_url and "/rest/v1/" in base_url:
        parts = base_url.split("/rest/v1/")
        if len(parts) > 0:
            base_url = parts[0]
    elif base_url and base_url.endswith("/"):
        base_url = base_url.rstrip("/")

    anon_key: str = os.getenv("SUPABASE_ANON_KEY")
    service_key: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY")  # Optional

    if not base_url:
        print("❌ Error: SUPABASE_URL not found in .env file.")
        return

    if not anon_key:
        print("❌ Error: SUPABASE_ANON_KEY not found in .env file.")
        return

    # Debug output
    print(f"📍 Base URL: {base_url}")

    print("=" * 60)
    print("SUPABASE FILTER TABLE ACCESS")
    print("=" * 60)
    print("\nAuthentication Options:")
    print("1. Service Role Key (Bypass RLS - Admin access)")
    print("2. Email/Password (User authentication)")
    print("3. Access Token (If you have one)")

    choice = input("\nSelect authentication method (1, 2, or 3): ").strip()

    try:
        if choice == "1":
            # Use service role key to bypass RLS
            if not service_key:
                print("\n⚠️ SUPABASE_SERVICE_ROLE_KEY not found in .env file.")
                print("\nTo use this method:")
                print("1. Go to your Supabase project settings")
                print("2. Navigate to API settings")
                print("3. Copy the 'service_role' key (NOT the anon key)")
                print("4. Add it to your .env file as: SUPABASE_SERVICE_ROLE_KEY=\"your_key\"")
                return

            print("\n🔑 Using Service Role Key (Admin Access)...")
            supabase: Client = create_client(base_url, service_key)

        elif choice == "2":
            # Email/Password authentication
            print("\n🔐 Email/Password Login")
            print("-" * 40)
            email = input("Email: ")
            import getpass
            password = getpass.getpass("Password: ")

            supabase: Client = create_client(base_url, anon_key)

            response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })

            user = response.user
            print(f"\n✅ Login successful! Welcome, {user.email}")
            print(f"User ID: {user.id}")

        elif choice == "3":
            # Manual access token
            print("\n🎫 Using Access Token")
            print("-" * 40)
            access_token = input("Paste your access token: ").strip()

            supabase: Client = create_client(base_url, anon_key)
            supabase.auth.set_session(access_token, "")  # Set the token manually

        else:
            print("❌ Invalid choice. Please run again and select 1, 2, or 3.")
            return

        # Fetch data from the filters.filter table
        print("\n🛰️ Fetching data from 'filters.filter' table...")
        data = supabase.schema("filters").table("filter").select("*").execute()

        if data.data:
            print(f"\n✅ Successfully fetched {len(data.data)} record(s)")
            print("\n" + "=" * 60)
            print("FILTER DATA:")
            print("=" * 60)
            print(json.dumps(data.data, indent=2))
        else:
            print("\n⚠️ No data found in 'filter' table")
            print("   (Table might be empty or RLS policies are blocking access)")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("• Ensure the 'filters.filter' table exists in your database")
        print("• Check RLS policies on the 'filters' schema allow your user to SELECT data")
        print("• Verify your credentials are correct")

if __name__ == "__main__":
    main()