"""
Test script to verify API client initialization works with programmatically set environment variables
This simulates the Databricks environment where env vars are set after import
"""
import os

# Set environment variables BEFORE importing the module (simulates Databricks setup)
os.environ['OPENAI_API_KEY'] = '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'
os.environ['OPENAI_API_BASE'] = 'https://openrouter.ai/api/v1'

print('='*70)
print('Testing OR-LLM-Agent API Client Initialization')
print('='*70)
print(f'API Key: {os.environ.get("OPENAI_API_KEY")[:20]}...')
print(f'API Base: {os.environ.get("OPENAI_API_BASE")}')
print()

import asyncio
from or_llm_eval_async_resilient import async_or_llm_agent

question = '''
A factory produces two products, A and B.
Product A requires 2 hours of labor and sells for $30.
Product B requires 1 hour of labor and sells for $40.
The factory has 100 hours of labor available.
How many units of each product should be produced to maximize revenue?
'''

async def test():
    print('Starting OR-LLM-Agent evaluation...\n')
    success, result, math_model, code = await async_or_llm_agent(
        question,
        model_name='deepseek-r1-0528:free',
        use_math_model=True,
        enable_debug=False
    )
    
    print('\n' + '='*70)
    print('RESULTS')
    print('='*70)
    print(f'Success: {success}')
    print(f'Result: {result}')
    
    if math_model:
        print(f'\nMathematical Model Generated: Yes ({len(str(math_model))} characters)')
    else:
        print('\nMathematical Model Generated: No')
    
    if code:
        print(f'Gurobi Code Generated: Yes ({len(code)} characters)')
    else:
        print('Gurobi Code Generated: No')
    
    return success

result = asyncio.run(test())

print('\n' + '='*70)
if result:
    print('✓ TEST PASSED - API client initialization works correctly!')
else:
    print('✗ TEST FAILED - API client initialization issue')
print('='*70)
