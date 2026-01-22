import requests
import json
import os
from dotenv import load_dotenv
 
load_dotenv()
 
response = requests.post(
  url="https://openrouter.ai/api/v1/chat/completions",
  headers={
    "Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}",
    "Content-Type": "application/json",
  },
  data=json.dumps({
    "model": "deepseek/deepseek-r1-0528:free",
    "messages": [
      {
        "role": "user",
        "content": "What is the meaning of life?"
      }
    ]
  }),
  verify=False
)
 
print(f"Status Code: {response.status_code}")
print(f"\nResponse:")
print(response.text)