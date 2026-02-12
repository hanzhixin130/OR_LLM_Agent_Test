# Quick Start: Model Selection Guide

This guide shows you how to quickly switch between the two primary OpenRouter models.

## Available Model Presets

| Preset Name    | Full Model Name                | Type      | Cost  | Best For                    |
|----------------|--------------------------------|-----------|-------|-----------------------------|
| `deepseek-free`| `deepseek/deepseek-r1-0528:free` | DeepSeek  | FREE  | Testing, Development        |
| `pony-alpha`   | `openrouter/pony-alpha`        | OpenRouter| Paid  | Production, Advanced tasks  |
| `claude-sonnet`| `claude-3-5-sonnet-20241022`   | Claude    | Paid  | Complex reasoning          |
| `gpt-4`        | `gpt-4`                        | OpenAI    | Paid  | General purpose            |
| `o3-mini`      | `o3-mini`                      | OpenAI    | Paid  | Fast, efficient (default)  |

## Quick Commands

### Run with DeepSeek (Free)
```bash
# Basic run
python or_llm_eval_async_resilient.py --model deepseek-free

# With math model generation
python or_llm_eval_async_resilient.py --model deepseek-free --math

# With debugging enabled
python or_llm_eval_async_resilient.py --model deepseek-free --math --debug

# Custom dataset
python or_llm_eval_async_resilient.py --model deepseek-free --data_path data/datasets/BWOR.json
```

### Run with Pony Alpha
```bash
# Basic run
python or_llm_eval_async_resilient.py --model pony-alpha

# With math model generation
python or_llm_eval_async_resilient.py --model pony-alpha --math

# With debugging enabled
python or_llm_eval_async_resilient.py --model pony-alpha --math --debug

# Custom dataset
python or_llm_eval_async_resilient.py --model pony-alpha --data_path data/datasets/BWOR.json
```

## Command Line Arguments

### Required Arguments
None - all have defaults

### Optional Arguments

| Argument      | Description                                    | Default                        |
|---------------|------------------------------------------------|--------------------------------|
| `--model`     | Model preset or full name                      | `o3-mini`                      |
| `--math`      | Generate mathematical model first              | `False`                        |
| `--debug`     | Enable debugging with multiple fix attempts    | `False`                        |
| `--data_path` | Path to dataset JSON file                      | `data/datasets/IndustryOR.json`|

## Examples

### 1. Test Both Models on Same Dataset
```bash
# Test with DeepSeek
python or_llm_eval_async_resilient.py --model deepseek-free --math --data_path data/datasets/IndustryOR.json

# Test with Pony Alpha
python or_llm_eval_async_resilient.py --model pony-alpha --math --data_path data/datasets/IndustryOR.json
```

### 2. Quick Test Single Problem
Use the sync version for quick single tests:
```bash
# With DeepSeek
python or_llm_eval.py --model deepseek-free --agent

# With Pony Alpha
python or_llm_eval.py --model pony-alpha --agent
```

### 3. Compare Performance
```bash
# Free model - baseline
python or_llm_eval_async_resilient.py --model deepseek-free --math --debug --data_path data/datasets/BWOR.json > results_deepseek.txt

# Advanced model - comparison
python or_llm_eval_async_resilient.py --model pony-alpha --math --debug --data_path data/datasets/BWOR.json > results_pony.txt
```

## Model Selection Tips

### When to Use DeepSeek Free (`deepseek-free`)
- ✅ Development and testing
- ✅ Budget-conscious projects
- ✅ Large-scale batch processing
- ✅ Initial prototyping
- ✅ Educational purposes

### When to Use Pony Alpha (`pony-alpha`)
- ✅ Production deployments
- ✅ Complex OR problems
- ✅ When accuracy is critical
- ✅ Problems requiring advanced reasoning
- ✅ Final validation runs

## Python Code Examples

### Using in Your Code

```python
from or_llm_eval import or_llm_agent

# Use DeepSeek free
success, result = or_llm_agent(
    user_question="A company needs to optimize...",
    model_name="deepseek/deepseek-r1-0528:free",
    max_attempts=3
)

# Use Pony Alpha
success, result = or_llm_agent(
    user_question="A company needs to optimize...",
    model_name="openrouter/pony-alpha",
    max_attempts=3
)
```

### Async Version

```python
from or_llm_eval_async_resilient import async_or_llm_agent
import asyncio

async def solve_problem():
    # Use DeepSeek
    success, result, math_model, code, output, attempts = await async_or_llm_agent(
        user_question="Optimization problem...",
        model_name="deepseek/deepseek-r1-0528:free",
        use_math_model=True,
        enable_debug=True
    )
    
    # Use Pony Alpha
    success, result, math_model, code, output, attempts = await async_or_llm_agent(
        user_question="Optimization problem...",
        model_name="openrouter/pony-alpha",
        use_math_model=True,
        enable_debug=True
    )

asyncio.run(solve_problem())
```

## Switching Models

### View Help
```bash
python or_llm_eval_async_resilient.py --help
```

This will show all available presets and examples.

### Custom Models
You can also use any OpenRouter model by providing the full name:
```bash
python or_llm_eval_async_resilient.py --model "anthropic/claude-3-opus"
```

## Environment Variables

You can set the API key in your `.env` file:
```env
OPENROUTER_API_KEY=your-key-here
```

Or the code will use the default key provided in the source.

## Troubleshooting

### Model Not Found
If you get a "model not found" error, check:
1. Model name spelling
2. API key is valid
3. Model is available on OpenRouter

### Connection Errors
The async version has built-in retry logic:
- Automatically retries up to 3 times
- Exponential backoff (60s, 120s, 180s)
- Detailed error logging

### Cost Concerns
- Use `deepseek-free` for all development
- Only use `pony-alpha` for final production runs
- Monitor usage on OpenRouter dashboard

## Getting Help

Run with verbose output:
```bash
python or_llm_eval_async_resilient.py --model deepseek-free --math --debug 2>&1 | tee debug.log
```

This saves all output to `debug.log` for analysis.
