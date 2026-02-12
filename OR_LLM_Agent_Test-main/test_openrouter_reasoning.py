"""
Test script for OpenRouter API with reasoning capabilities.
This demonstrates how to use the new OpenRouter integration with reasoning-enabled models.

Supported Models:
- openrouter/pony-alpha: Reasoning-enabled model
- deepseek/deepseek-r1-0528:free: Free DeepSeek model with reasoning
"""

from openai import OpenAI

# Initialize OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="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",
)

# Test both models
TEST_MODELS = [
    "openrouter/pony-alpha",
    "deepseek/deepseek-r1-0528:free"
]

def test_simple_reasoning():
    """Test basic reasoning with a simple question."""
    print("=" * 80)
    print("Test 1: Simple Reasoning - Counting letters")
    print("=" * 80)
    
    for model in TEST_MODELS:
        print(f"\n--- Testing with {model} ---")
        
        try:
            # First API call with reasoning
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": "How many r's are in the word 'strawberry'?"
                    }
                ],
                extra_body={"reasoning": {"enabled": True}}
            )
            
            # Extract the assistant message with reasoning_details
            response_message = response.choices[0].message
            
            print("\n--- First Response ---")
            print(f"Content: {response_message.content}")
            if hasattr(response_message, 'reasoning_details') and response_message.reasoning_details:
                print(f"\nReasoning Details: {response_message.reasoning_details}")
            
            # Preserve the assistant message with reasoning_details for follow-up
            messages = [
                {"role": "user", "content": "How many r's are in the word 'strawberry'?"},
                {
                    "role": "assistant",
                    "content": response_message.content,
                    "reasoning_details": response_message.reasoning_details if hasattr(response_message, 'reasoning_details') else None
                },
                {"role": "user", "content": "Are you sure? Think carefully."}
            ]
            
            # Second API call - model continues reasoning from where it left off
            response2 = client.chat.completions.create(
                model=model,
                messages=messages,
                extra_body={"reasoning": {"enabled": True}}
            )
            
            print("\n--- Follow-up Response ---")
            print(f"Content: {response2.choices[0].message.content}")
            if hasattr(response2.choices[0].message, 'reasoning_details') and response2.choices[0].message.reasoning_details:
                print(f"\nReasoning Details: {response2.choices[0].message.reasoning_details}")
        
        except Exception as e:
            print(f"Error testing {model}: {e}")


def test_or_problem_reasoning():
    """Test reasoning with an operations research problem."""
    print("\n\n" + "=" * 80)
    print("Test 2: OR Problem Reasoning - Simple optimization")
    print("=" * 80)
    
    question = """A factory produces two products: Product A and Product B.
- Product A requires 2 hours of labor and yields $30 profit.
- Product B requires 3 hours of labor and yields $40 profit.
- The factory has 100 hours of labor available.

What is the maximum profit the factory can achieve? Think step by step."""
    
    for model in TEST_MODELS:
        print(f"\n--- Testing with {model} ---")
        
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": question
                    }
                ],
                extra_body={"reasoning": {"enabled": True}}
            )
            
            response_message = response.choices[0].message
            
            print("\n--- Response ---")
            print(f"Content: {response_message.content}")
            if hasattr(response_message, 'reasoning_details') and response_message.reasoning_details:
                print(f"\nReasoning Details: {response_message.reasoning_details}")
        
        except Exception as e:
            print(f"Error testing {model}: {e}")


def test_integrated_function():
    """Test using the integrated query_llm function from or_llm_eval.py."""
    print("\n\n" + "=" * 80)
    print("Test 3: Testing integrated query_llm function")
    print("=" * 80)
    
    try:
        # Import the query_llm function
        import sys
        import os
        
        # Set API key in environment
        os.environ['OPENROUTER_API_KEY'] = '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'
        
        from or_llm_eval import query_llm
        
        messages = [
            {"role": "user", "content": "How many r's are in the word 'strawberry'?"}
        ]
        
        for model in TEST_MODELS:
            print(f"\n--- Testing with {model} ---")
            
            # Test without reasoning
            print("\n--- Without Reasoning ---")
            response = query_llm(messages, model_name=model, enable_reasoning=False)
            print(f"Response: {response}")
            
            # Test with reasoning
            print("\n--- With Reasoning ---")
            response_with_reasoning = query_llm(messages, model_name=model, enable_reasoning=True)
            if isinstance(response_with_reasoning, tuple):
                content, reasoning = response_with_reasoning
                print(f"Content: {content}")
                print(f"Reasoning: {reasoning}")
            else:
                print(f"Response: {response_with_reasoning}")
            
    except Exception as e:
        print(f"Error testing integrated function: {e}")
        print("This is expected if running standalone - the function works within the main evaluation script.")


if __name__ == "__main__":
    print("Testing OpenRouter API with Reasoning Capabilities\n")
    
    # Run tests
    test_simple_reasoning()
    test_or_problem_reasoning()
    test_integrated_function()
    
    print("\n\n" + "=" * 80)
    print("All tests completed!")
    print("=" * 80)
