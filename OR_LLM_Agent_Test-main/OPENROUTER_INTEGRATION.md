# OpenRouter API Integration Guide

This guide explains how to use the OpenRouter API integration with reasoning capabilities in the OR LLM Agent project.

## Overview

OpenRouter provides access to various LLM models through a unified API. This integration includes support for reasoning-enabled models like "openrouter/pony-alpha" that can show their chain-of-thought reasoning.

## Configuration

### Environment Variables

Add your OpenRouter API key to your `.env` file:

```env
OPENROUTER_API_KEY="sk-or-v1-your-api-key-here"
```

The default key is already configured in the code, but it's recommended to use your own key via environment variables for production use.

### API Setup

The OpenRouter client is initialized automatically in both `or_llm_eval.py` and `or_llm_eval_async_resilient.py`:

```python
# OpenRouter API setup
openrouter_api_data = dict(
    api_key = os.getenv("OPENROUTER_API_KEY", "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"),
    base_url = "https://openrouter.ai/api/v1"
)

# Client initialization
openrouter_client = openai.OpenAI(
    api_key=openrouter_api_data['api_key'],
    base_url=openrouter_api_data['base_url']
)
```

## Usage

### Basic Usage

Use OpenRouter models by specifying the model name with the appropriate prefix:

```python
from or_llm_eval import query_llm

messages = [
    {"role": "user", "content": "What is the optimal solution to this LP problem?"}
]

# Basic call without reasoning - DeepSeek free model
response = query_llm(messages, model_name="deepseek/deepseek-r1-0528:free")
print(response)

# Or use Pony Alpha
response = query_llm(messages, model_name="openrouter/pony-alpha")
print(response)
```

### Reasoning Mode

Enable reasoning mode to get the model's chain-of-thought (works with both DeepSeek and Pony Alpha):

```python
# Call with reasoning enabled - DeepSeek
response = query_llm(
    messages, 
    model_name="deepseek/deepseek-r1-0528:free",
    enable_reasoning=True
)

# Or with Pony Alpha
response = query_llm(
    messages, 
    model_name="openrouter/pony-alpha",
    enable_reasoning=True
)

# response can be either:
# - A string (if no reasoning details available)
# - A tuple (content, reasoning_details) if reasoning is available

if isinstance(response, tuple):
    content, reasoning_details = response
    print("Response:", content)
    print("Reasoning:", reasoning_details)
else:
    print("Response:", response)
```

### Multi-turn Conversations with Reasoning

For multi-turn conversations that preserve reasoning context:

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="your-openrouter-api-key",
)

# First call with reasoning
response = client.chat.completions.create(
    model="openrouter/pony-alpha",
    messages=[
        {"role": "user", "content": "How many r's are in 'strawberry'?"}
    ],
    extra_body={"reasoning": {"enabled": True}}
)

response_message = response.choices[0].message

# Preserve reasoning for next turn
messages = [
    {"role": "user", "content": "How many r's are in 'strawberry'?"},
    {
        "role": "assistant",
        "content": response_message.content,
        "reasoning_details": response_message.reasoning_details
    },
    {"role": "user", "content": "Are you sure? Think carefully."}
]

# Continue conversation
response2 = client.chat.completions.create(
    model="openrouter/pony-alpha",
    messages=messages,
    extra_body={"reasoning": {"enabled": True}}
)
```

### Async Usage

The async version works similarly:

```python
from or_llm_eval_async_resilient import async_query_llm
import asyncio

async def main():
    messages = [{"role": "user", "content": "Solve this OR problem..."}]
    
    success, response = await async_query_llm(
        messages,
        model_name="openrouter/pony-alpha",
        enable_reasoning=True
    )
    
    if success:
        if isinstance(response, tuple):
            content, reasoning = response
            print("Content:", content)
            print("Reasoning:", reasoning)
        else:
            print("Response:", response)
    else:
        print("Error:", response)

asyncio.run(main())
```

## Testing

Run the test script to verify the OpenRouter integration:

```bash
python test_openrouter_reasoning.py
```

This will run three tests:
1. Simple reasoning with letter counting
2. OR problem reasoning with optimization
3. Integration test with the query_llm function

## Available Models

OpenRouter provides access to various models. The project supports two primary OpenRouter models with easy presets:

### Primary Models

1. **DeepSeek R1 Free** (`deepseek-free`)
   - Full name: `deepseek/deepseek-r1-0528:free`
   - Free tier model with reasoning capabilities
   - Good for testing and development

2. **Pony Alpha** (`pony-alpha`)
   - Full name: `openrouter/pony-alpha`
   - Advanced reasoning-enabled model
   - Shows detailed chain-of-thought

### Using Model Presets

```bash
# Use DeepSeek free model
python or_llm_eval_async_resilient.py --model deepseek-free --math --debug

# Use Pony Alpha model
python or_llm_eval_async_resilient.py --model pony-alpha --math --debug
```

### Other Available Models

OpenRouter also provides access to many other models:
- `claude-sonnet` - Claude 3.5 Sonnet
- `gpt-4` - GPT-4
- `o3-mini` - OpenAI O3-mini (default)
- And many more (check https://openrouter.ai/docs for full list)

To use reasoning features, make sure the model supports it and set `enable_reasoning=True`.

## Integration with OR LLM Agent

The OpenRouter integration works seamlessly with the existing OR LLM Agent workflow. You can easily switch between models:

### Using Model Presets (Recommended)

```bash
# Use DeepSeek free model
python or_llm_eval_async_resilient.py --model deepseek-free --math --debug

# Use Pony Alpha model
python or_llm_eval_async_resilient.py --model pony-alpha --math --debug

# Other presets
python or_llm_eval_async_resilient.py --model claude-sonnet --math
python or_llm_eval_async_resilient.py --model gpt-4 --debug
```

### Using Full Model Names

```python
# Use DeepSeek model in code
success, result = or_llm_agent(
    user_question="Your OR problem description...",
    model_name="deepseek/deepseek-r1-0528:free",
    max_attempts=3
)

# Or use Pony Alpha
success, result = or_llm_agent(
    user_question="Your OR problem description...",
    model_name="openrouter/pony-alpha",
    max_attempts=3
)
```

The agent will automatically:
1. Generate mathematical model
2. Create Gurobi code
3. Execute and fix code
4. Return optimal solution

All using the OpenRouter model you specified.

## Benefits

1. **Access to Multiple Models**: Single API for many different LLMs
2. **Reasoning Support**: Get chain-of-thought for better transparency
3. **Cost Optimization**: Choose models based on cost/performance needs
4. **Fallback Options**: Use different models if one is unavailable
5. **Unified Interface**: Same code structure as OpenAI client

## Troubleshooting

### Connection Errors

If you encounter connection errors:

```python
# The async version has built-in retry logic
success, response = await async_query_llm(
    messages,
    model_name="openrouter/pony-alpha",
    max_attempts=5  # Increase retry attempts
)
```

### Missing Reasoning Details

If reasoning details are not returned:

1. Verify the model supports reasoning
2. Check that `enable_reasoning=True` is set
3. Some models may not always return reasoning details

### API Key Issues

Ensure your API key is properly set:

```python
import os
os.environ['OPENROUTER_API_KEY'] = 'your-key-here'
```

Or create a `.env` file with the key.

## Additional Resources

- OpenRouter Documentation: https://openrouter.ai/docs
- OpenRouter API Reference: https://openrouter.ai/docs/api-reference
- Model Pricing: https://openrouter.ai/models
- Reasoning Models: Check OpenRouter docs for models that support reasoning

## Support

For issues specific to this integration, check:
1. The test script output: `test_openrouter_reasoning.py`
2. API logs in the console output
3. OpenRouter status page for service issues
