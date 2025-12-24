import requests
import pandas as pd
import google.generativeai as genai
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
load_dotenv()
# --- CONFIGURATION ---
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = "sb_publishable_1vMdTXfVMFG9PDa9ZsBwow_kTQgIJAN"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)

# 1. The Tool Function (Gemini will decide the 'hours_back' and 'columns')
def fetch_biomass_data(hours_back: int, columns: list = None):
    """
    Fetches sensor data from the biomass_harvest table.
    Args:
        hours_back: Number of hours of history to fetch based on user request.
        columns: List of specific columns to retrieve.
    """
    if not columns:
        columns = ["date_time", "harvest_temperature", "harvest_ph", "turbidity"]
    
    start_time = (datetime.now() - timedelta(hours=hours_back)).isoformat()
    
    headers = {"apikey": SUPABASE_ANON_KEY, "Authorization": f"Bearer {SUPABASE_ANON_KEY}"}
    params = {
        "select": ",".join(columns),
        "date_time": f"gte.{start_time}",
        "order": "date_time.asc"
    }

    print(f"🛰️ ACTION: AI requested last {hours_back} hours of data.")
    response = requests.get(SUPABASE_URL, headers=headers, params=params)
    return response.json()

# 2. Setup the Model with System Instructions
# IMPORTANT: We tell the AI what "Today" is so it can calculate time.
current_time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

model = genai.GenerativeModel(
    model_name='gemini-1.5-flash', # Switching to 1.5-flash often avoids the 'limit 0' error on free tier
    tools=[fetch_biomass_data],
    system_instruction=f"You are a bioprocess assistant. The current time is {current_time_str}. "
                       "Use the fetch_biomass_data tool to get data based on user questions."
)

chat = model.start_chat(enable_automatic_function_calling=True)

# 3. Test the AI's Decision Making
user_query = "What was the average harvest temp in the last day?" 
print(f"User: {user_query}")

try:
    response = chat.send_message(user_query)
    print(f"\nGemini: {response.text}")
except Exception as e:
    print(f"\n❌ Error: {e}")