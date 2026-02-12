"""
FastAPI Web Interface for OR LLM Agent
Provides a web interface for users to submit queries and view AI responses with thinking process
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List
import sys
import os
from pathlib import Path
import json
from datetime import datetime
import asyncio

# Add parent directory to path to import or_llm modules
sys.path.append(str(Path(__file__).parent.parent))

try:
    from or_llm_eval_async_resilient import (
        initialize_clients,
        async_query_llm,
        MODEL_PRESETS
    )
except ImportError as e:
    print(f"Warning: Could not import or_llm modules. Error: {e}")
    initialize_clients = None
    async_query_llm = None
    MODEL_PRESETS = {}

app = FastAPI(title="OR LLM Agent Web Interface")

# Mount static files
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")

class QueryRequest(BaseModel):
    question: str
    model: str = "deepseek-free"
    enable_reasoning: bool = True
    temperature: float = 0.7
    max_tokens: int = 4000

class QueryResponse(BaseModel):
    answer: str
    thinking_process: Optional[str] = None
    model_used: str
    timestamp: str
    tokens_used: Optional[int] = None
    error: Optional[str] = None

# Store conversation history
conversation_history: List[dict] = []

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main HTML page"""
    html_path = Path(__file__).parent / "static" / "index.html"
    if html_path.exists():
        return html_path.read_text()
    return """
    <html>
        <head><title>OR LLM Agent</title></head>
        <body>
            <h1>OR LLM Agent Web Interface</h1>
            <p>Static files not found. Please check installation.</p>
        </body>
    </html>
    """

@app.get("/api/models")
async def get_models():
    """Get available models"""
    models = list(MODEL_PRESETS.keys()) if MODEL_PRESETS else ["deepseek-free", "claude-sonnet", "gpt-4"]
    return {"models": models}

@app.post("/api/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a user query and return AI response with thinking process"""
    timestamp = datetime.now().isoformat()
    
    try:
        if not async_query_llm:
            return QueryResponse(
                answer="Error: LLM modules not properly loaded",
                model_used=request.model,
                timestamp=timestamp,
                error="Module import error"
            )
        
        # Initialize clients if not already done
        clients = initialize_clients() if initialize_clients else {}
        
        # Determine which client to use based on model
        model_name = MODEL_PRESETS.get(request.model, request.model) if MODEL_PRESETS else request.model
        
        # Format messages for the LLM with English language instruction
        messages = [
            {"role": "system", "content": "You are a helpful AI assistant. Always respond in English, regardless of the language of the input question."},
            {"role": "user", "content": request.question}
        ]
        
        # Query the LLM
        success, result = await async_query_llm(
            messages=messages,
            model_name=model_name,
            temperature=request.temperature,
            max_attempts=3,
            enable_reasoning=request.enable_reasoning
        )
        
        if not success:
            return QueryResponse(
                answer="Error: Failed to get response from LLM",
                model_used=model_name,
                timestamp=timestamp,
                error=str(result)
            )
        
        # Extract thinking process if available
        thinking_process = None
        answer = result
        
        # Handle reasoning models that return (content, reasoning_details)
        if isinstance(result, tuple) and len(result) == 2:
            answer, reasoning_details = result
            thinking_process = str(reasoning_details) if reasoning_details else None
        
        if isinstance(result, dict):
            answer = result.get("answer", str(result))
            thinking_process = result.get("thinking", result.get("reasoning"))
        
        response = QueryResponse(
            answer=answer,
            thinking_process=thinking_process,
            model_used=request.model,
            timestamp=timestamp
        )
        
        # Store in conversation history
        conversation_history.append({
            "question": request.question,
            "response": response.dict(),
            "timestamp": timestamp
        })
        
        return response
        
    except Exception as e:
        error_msg = f"Error processing query: {str(e)}"
        print(error_msg)
        return QueryResponse(
            answer="An error occurred while processing your query.",
            model_used=request.model,
            timestamp=timestamp,
            error=error_msg
        )

@app.get("/api/history")
async def get_history():
    """Get conversation history"""
    return {"history": conversation_history}

@app.delete("/api/history")
async def clear_history():
    """Clear conversation history"""
    conversation_history.clear()
    return {"message": "History cleared"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time streaming responses"""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            query_data = json.loads(data)
            
            # Send initial acknowledgment
            await websocket.send_json({
                "type": "status",
                "message": "Processing your query..."
            })
            
            # Process query (simplified for WebSocket)
            try:
                question = query_data.get("question", "")
                model = query_data.get("model", "deepseek-free")
                
                # Send thinking process updates
                await websocket.send_json({
                    "type": "thinking",
                    "content": f"Analyzing query with {model}..."
                })
                
                # Simulate processing (replace with actual LLM call)
                await asyncio.sleep(0.5)
                
                await websocket.send_json({
                    "type": "response",
                    "content": f"Response for: {question}",
                    "model": model
                })
                
            except Exception as e:
                await websocket.send_json({
                    "type": "error",
                    "message": str(e)
                })
                
    except WebSocketDisconnect:
        print("WebSocket disconnected")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
