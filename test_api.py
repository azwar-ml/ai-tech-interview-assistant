import os
from dotenv import load_dotenv
from groq import Groq
from llm_router import PRIMARY_MODEL, BACKUP_MODEL

# Load the keys from your .env file
load_dotenv()
GROQ_TOKEN = os.getenv("GROQ_API_KEY")

print("====================================")
print("🔍 API DIAGNOSTIC TEST")
print("====================================\n")

# 1. Test Primary Groq Model
print(f"Testing Primary Groq Model ({PRIMARY_MODEL})...")
try:
    groq_client = Groq(api_key=GROQ_TOKEN)
    response = groq_client.chat.completions.create(
        model=PRIMARY_MODEL,
        messages=[{"role": "user", "content": "Say exactly: 'Primary Groq model is working!'"}],
        max_completion_tokens=1500,
        reasoning_effort="low"
    )
    if response.choices:
        print("✅ SUCCESS! AI said:", response.choices[0].message.content)
    else:
        print("❌ PRIMARY GROQ MODEL RETURNED NO CHOICES")
except Exception as e:
    print("❌ PRIMARY GROQ MODEL FAILED!")
    print(f"Error Details: {e}")

print("\n------------------------------------\n")

# 2. Test Backup Groq Model
print(f"Testing Backup Groq Model ({BACKUP_MODEL})...")
try:
    groq_client = Groq(api_key=GROQ_TOKEN)
    response = groq_client.chat.completions.create(
        model=BACKUP_MODEL,
        messages=[{"role": "user", "content": "Say exactly: 'Backup Groq model is working!'"}],
        max_completion_tokens=1500,
        reasoning_effort="low"
    )
    if response.choices:
        print("✅ SUCCESS! AI said:", response.choices[0].message.content)
    else:
        print("❌ BACKUP GROQ MODEL RETURNED NO CHOICES")
except Exception as e:
    print("❌ BACKUP GROQ MODEL FAILED!")
    print(f"Error Details: {e}")

print("\n====================================")