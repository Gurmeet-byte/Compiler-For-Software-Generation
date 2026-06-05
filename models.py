import os
from google import genai

# Make sure you replaced this with your actual key
client = genai.Client(api_key="AQ.Ab8RN6IHHlWjjuMpTXTKES6dcFxfhUrFAZeKt0UNXT3_5sVDnw")

print("--- FETCHING CURRENT AVAILABLE MODELS ---\n")

try:
    # Fetch the live list directly
    model_list = client.models.list()
    
    # Directly print the properties straight from the generator
    for model in model_list:
        print(f"📌 Model Name: {model.name}")
        print(f"   Supported Methods: {model.supported_generation_methods}")
        print("-" * 50)
            
except Exception as e:
    print(f"🚨 An error occurred: {e}")
