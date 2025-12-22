import requests
import pandas as pd
import google.generativeai as genai
from datetime import datetime, timedelta
import time
# --- CONFIGURATION ---
# Supabase Details
SUPABASE_URL = "https://mdqnqnyxevocsuaatmpz.supabase.co/rest/v1/biomass_harvest"
SUPABASE_ANON_KEY = "sb_publishable_1vMdTXfVMFG9PDa9ZsBwow_kTQgIJAN"

# Gemini Details (Get yours at https://aistudio.google.com/)
GEMINI_API_KEY = "AIzaSyDHA2sQL_pApH3GgKA1OP7kJrcR3MJu6bY"

# Setup Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-3-pro-preview')

def fetch_supabase_data():
    """Fetches the last 48 hours of harvest data."""
    two_days_ago = (datetime.now() - timedelta(hours=20)).isoformat()
    
    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {SUPABASE_ANON_KEY}"
    }
    params = {
        "select": "date_time,harvest_temperature,harvest_ph,turbidity,permeate_flow",
        "date_time": f"gte.{two_days_ago}",
        "order": "date_time.asc"
    }

    print("🛰️ Fetching data from Supabase...")
    response = requests.get(SUPABASE_URL, headers=headers, params=params)
    response.raise_for_status()
    return response.json()

def analyze_with_gemini(data):
    """Sends the data to Gemini for analysis."""
    # Convert list to a readable text format for the AI
    df = pd.DataFrame(data)
    data_summary = df.to_string(index=False)

    prompt = f"""
    You are an expert bioprocess engineer. I am providing you with harvest filtration data 
    from the last 6 hours. Please analyze it for the following:
    
    1. Trends: Are there any concerning spikes in temperature or turbidity?
    2. Efficiency: Is the permeate flow stable or decreasing (indicating fouling)?
    3. Summary: Give me a 3-sentence executive summary of the process health.

    DATA:
    {data_summary}
    """

    print("🤖 Sending data to Gemini for analysis...")
    response = model.generate_content(prompt)
    return response.text

# --- EXECUTION ---

try:
    harvest_data = fetch_supabase_data()
    
    if not harvest_data:
        print("❌ No data found for the last 48 hours.")
    else:
        analysis = analyze_with_gemini(harvest_data)
        print("\n--- GEMINI ANALYSIS REPORT ---")
        print(analysis)

except Exception as e:
    print(f"⚠️ Error: {e}")

