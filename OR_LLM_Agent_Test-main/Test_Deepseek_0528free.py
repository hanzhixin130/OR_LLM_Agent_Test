import os
from openai import OpenAI
import httpx

# ============================================================
# FOR DATABRICKS: Uncomment the lines below
# ============================================================
# os.environ['OPENAI_API_KEY'] = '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'
# os.environ['OPENAI_API_BASE'] = 'https://openrouter.ai/api/v1'

# For local testing: load from .env file
if not os.environ.get('OPENAI_API_KEY'):
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

print("Testing DeepSeek R1 0528 Free Model")
print("=" * 60)
print(f"API Base: {os.getenv('OPENAI_API_BASE')}")
print(f"API Key: {os.getenv('OPENAI_API_KEY')[:20]}..." if os.getenv('OPENAI_API_KEY') else "API Key: Not set")
print("=" * 60)

# Create OpenAI client pointing to OpenRouter
client = OpenAI(
    api_key=os.getenv('OPENAI_API_KEY'),
    base_url='https://openrouter.ai/api/v1',
    http_client=httpx.Client(verify=False)
)

try:
    response = client.chat.completions.create(
        model='deepseek/deepseek-r1-0528:free',
        messages=[
            {
                'role': 'user',
                'content': 'How to Learn AI? Answer in one sentence.'
            }
        ]
    )
    
    print("\n✓ SUCCESS!")
    print("\nModel Response:")
    print("-" * 60)
    print(response.choices[0].message.content)
    print("-" * 60)
    print(f"\nModel: {response.model}")
    print(f"Tokens used: {response.usage.total_tokens}")
    
except Exception as e:
    print(f"\n✗ ERROR: {e}")
    print("\nMake sure your API key is set correctly.")