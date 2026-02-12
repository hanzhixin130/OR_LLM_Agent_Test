# 📐 Web Interface Project Structure & Architecture

Complete technical documentation for the OR LLM Agent Web Interface project.

## 📁 Directory Structure

```
web_interface/
│
├── 🐍 Backend (Python/FastAPI)
│   ├── app.py                      # Main FastAPI application
│   └── requirements.txt            # Python dependencies
│
├── 🌐 Frontend (HTML/CSS/JS)
│   └── static/
│       ├── index.html              # Main UI interface
│       ├── style.css               # Styling and layout
│       └── script.js               # Frontend logic and API calls
│
├── 🐳 Docker Configuration
│   ├── Dockerfile                  # Container image definition
│   ├── docker-compose.yml          # Multi-container orchestration
│   └── .dockerignore              # Build exclusions
│
├── ⚙️ Configuration
│   └── .env.example               # Environment variables template
│
├── 🚀 Startup Scripts
│   ├── start.ps1                  # Windows PowerShell script
│   └── start.sh                   # Linux/Mac bash script
│
└── 📚 Documentation
    ├── README.md                   # Comprehensive documentation
    ├── QUICKSTART.md              # Quick start guide
    └── PROJECT_STRUCTURE.md       # This file
```

## 🔍 File Details

### Backend Components

#### `app.py` (294 lines)
**Purpose**: FastAPI web server with AI model integration

**Key Components**:
- `FastAPI app`: Main web application instance
- `QueryRequest`: Pydantic model for incoming queries
- `QueryResponse`: Pydantic model for responses
- `conversation_history`: In-memory conversation storage

**API Endpoints**:
```python
GET  /                    # Serve HTML interface
GET  /api/models         # Get available AI models
POST /api/query          # Submit query to AI
GET  /api/history        # Get conversation history
DELETE /api/history      # Clear conversation history
GET  /health             # Health check endpoint
WS   /ws                 # WebSocket for real-time updates
```

**Dependencies**:
- `fastapi`: Web framework
- `uvicorn`: ASGI server
- `websockets`: Real-time communication
- `pydantic`: Data validation
- Parent modules: `or_llm_eval_async_resilient`, `utils`

**Key Functions**:
```python
initialize_clients()      # Setup AI API clients
async_query_llm()        # Query AI models asynchronously
read_root()              # Serve main HTML page
process_query()          # Handle AI query requests
websocket_endpoint()     # Handle WebSocket connections
```

#### `requirements.txt` (15 lines)
**Purpose**: Python package dependencies

**Core Dependencies**:
```
fastapi==0.109.0          # Web framework
uvicorn[standard]==0.27.0 # ASGI server
websockets==12.0          # WebSocket support
pydantic==2.10.6          # Data validation
anthropic==0.49.0         # Claude API
openai==1.66.3            # OpenAI/OpenRouter API
python-dotenv==1.0.1      # Environment variables
gurobipy==10.0.3          # Optimization solver
```

### Frontend Components

#### `static/index.html` (87 lines)
**Purpose**: Main user interface

**Sections**:
1. **Header**: Title and branding
2. **Configuration Panel**: Model and parameter settings
3. **Query Panel**: Question input area
4. **Response Panel**: AI answer display
5. **Thinking Process Panel**: Reasoning visualization
6. **History Panel**: Conversation tracking
7. **Footer**: Status and version info

**Key Elements**:
```html
<select id="model-select">        <!-- Model selection -->
<textarea id="question-input">    <!-- Query input -->
<div id="response-container">     <!-- AI response -->
<div id="thinking-container">     <!-- Thinking process -->
<div id="history-container">      <!-- Conversation history -->
```

#### `static/style.css` (366 lines)
**Purpose**: Visual styling and responsive design

**CSS Variables**:
```css
--primary-color: #2563eb    /* Blue accent */
--secondary-color: #64748b  /* Gray text */
--success-color: #10b981    /* Green status */
--danger-color: #ef4444     /* Red errors */
--bg-color: #f8fafc         /* Light background */
```

**Grid Layout**:
```css
.main-content {
    grid-template-areas:
        "config query"      /* Top row */
        "config response"   /* Middle row */
        "thinking thinking" /* Full width */
        "history history";  /* Full width */
}
```

**Responsive Breakpoints**:
- Desktop: > 768px (2-column grid)
- Mobile: ≤ 768px (single column)

#### `static/script.js` (290 lines)
**Purpose**: Frontend logic and API interaction

**Key Functions**:
```javascript
loadModels()              // Fetch available AI models
submitQuery()             // Send query to backend (line 40)
displayResponse()         // Render AI response (line 92)
formatResponse()          // Format text with markdown (line 123)
loadHistory()             // Fetch conversation history (line 145)
checkHealth()             // Monitor server status (line 209)
connectWebSocket()        // Setup real-time connection (line 236)
```

**Event Listeners**:
- Submit button click → `submitQuery()`
- Clear button click → Clear input
- Temperature slider → Update display value
- Ctrl/Cmd + Enter → Submit query
- DOMContentLoaded → Initialize interface

**API Interactions**:
```javascript
POST /api/query          // Submit user question
GET  /api/models         // Load model options
GET  /api/history        // Retrieve past queries
DELETE /api/history      // Clear all history
GET  /health             // Check server status
```

### Docker Configuration

#### `Dockerfile` (42 lines)
**Purpose**: Container image definition

**Build Stages**:
1. Base image: `python:3.10-slim`
2. Install system dependencies (gcc, g++, curl)
3. Install Python packages from requirements.txt
4. Copy application code
5. Create directories
6. Expose port 8000
7. Configure health check

**Entry Point**:
```dockerfile
CMD ["python", "web_interface/app.py"]
```

**Health Check**:
```dockerfile
HEALTHCHECK --interval=30s --timeout=10s \
    CMD curl -f http://localhost:8000/health
```

#### `docker-compose.yml` (47 lines)
**Purpose**: Multi-container orchestration

**Service Configuration**:
```yaml
services:
  or-llm-web:
    build: ../                     # Build from parent context
    ports: ["8000:8000"]          # Expose to host
    volumes:                       # Mount for development
      - ../or_llm_eval.py:/app/or_llm_eval.py
      - ./static:/app/web_interface/static
    networks: [or-llm-network]    # Isolated network
    restart: unless-stopped       # Auto-restart policy
```

**Environment Variables**:
- `OPENAI_API_KEY`: OpenAI authentication
- `ANTHROPIC_API_KEY`: Claude authentication
- `OPENROUTER_API_KEY`: OpenRouter authentication
- `GUROBI_CS_MANAGER`: Gurobi server URL
- `LOG_LEVEL`: Logging verbosity

#### `.dockerignore` (42 lines)
**Purpose**: Exclude files from Docker build

**Excluded**:
- Python cache (`__pycache__/`, `*.pyc`)
- Virtual environments (`venv/`, `env/`)
- IDE files (`.vscode/`, `.idea/`)
- Documentation (`*.md`, `docs/`)
- Test files (`tests/`, `*_test.py`)
- Data files (`data/`, `*.csv`, `*.json`)

### Configuration Files

#### `.env.example` (13 lines)
**Purpose**: Environment variable template

**Required Variables**:
```env
OPENAI_API_KEY=sk-...             # OpenAI API key
ANTHROPIC_API_KEY=sk-ant-...      # Anthropic API key
OPENROUTER_API_KEY=sk-or-v1-...   # OpenRouter API key
```

**Optional Variables**:
```env
GRB_LICENSE_FILE=/path/to/license # Gurobi license
GUROBI_CS_MANAGER=https://...     # Gurobi server
LOG_LEVEL=info                    # Logging level
HOST=0.0.0.0                      # Bind address
PORT=8000                         # Listen port
```

### Startup Scripts

#### `start.ps1` (66 lines)
**Purpose**: Windows PowerShell automation script

**Commands**:
```powershell
.\start.ps1            # Start services
.\start.ps1 down       # Stop services
.\start.ps1 restart    # Restart services
.\start.ps1 logs       # View logs
.\start.ps1 status     # Check status
.\start.ps1 clean      # Clean up Docker
.\start.ps1 dev        # Local development mode
```

**Features**:
- Colorized output
- Environment file validation
- Docker prerequisite checks
- Error handling

#### `start.sh` (66 lines)
**Purpose**: Linux/Mac bash automation script

**Commands**: Same as `start.ps1` but for Unix systems

**Requirements**:
- Bash shell
- Docker and docker-compose installed
- Execute permissions (`chmod +x start.sh`)

## 🏗️ Architecture Overview

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Web Browser                          │
│  ┌───────────┐  ┌──────────┐  ┌────────────────────────┐  │
│  │  HTML UI  │←→│   CSS    │←→│    JavaScript          │  │
│  │ (index)   │  │ (style)  │  │    (script.js)         │  │
│  └───────────┘  └──────────┘  └────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/WebSocket
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend (app.py)                  │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────┐  │
│  │   REST API   │  │  WebSocket   │  │  Static Files   │  │
│  │  Endpoints   │  │   Handler    │  │    Serving      │  │
│  └──────────────┘  └──────────────┘  └─────────────────┘  │
└────────────────────────┬───────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│              AI Model Integration Layer                      │
│  ┌───────────────────────────────────────────────────────┐ │
│  │     or_llm_eval_async_resilient.py (Parent Module)   │ │
│  │  ┌──────────┐  ┌──────────┐  ┌───────────────────┐  │ │
│  │  │ OpenAI   │  │ Anthropic│  │   OpenRouter      │  │ │
│  │  │ Client   │  │  Client  │  │     Client        │  │ │
│  │  └──────────┘  └──────────┘  └───────────────────┘  │ │
│  └───────────────────────────────────────────────────────┘ │
└────────────────────────┬───────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                    External AI APIs                          │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────┐  │
│  │ OpenAI API   │  │ Anthropic    │  │  OpenRouter     │  │
│  │  (GPT-4)     │  │   (Claude)   │  │  (DeepSeek)     │  │
│  └──────────────┘  └──────────────┘  └─────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

```
User Input → Frontend (script.js)
    ↓
    POST /api/query
    ↓
Backend (app.py) → process_query()
    ↓
    initialize_clients() → Setup AI clients
    ↓
    async_query_llm() → Query AI model
    ↓
    Extract answer & thinking process
    ↓
    Store in conversation_history
    ↓
    Return QueryResponse
    ↓
Frontend receives response
    ↓
    displayResponse() → Render answer
    ↓
    Display thinking process
    ↓
    loadHistory() → Update history panel
```

### Request/Response Flow

```javascript
// Frontend → Backend
{
  "question": "Solve optimization problem...",
  "model": "deepseek-free",
  "enable_reasoning": true,
  "temperature": 0.7,
  "max_tokens": 4000
}

// Backend → Frontend
{
  "answer": "Here's the solution...",
  "thinking_process": "Step 1: Analyze... Step 2: ...",
  "model_used": "deepseek-free",
  "timestamp": "2026-02-11T10:30:00",
  "tokens_used": 1234,
  "error": null
}
```

## 🔑 Key Technical Decisions

### 1. **FastAPI Framework**
- **Why**: Async support, automatic API docs, type validation
- **Alternative**: Flask (simpler but no async), Django (overkill)

### 2. **Single-Page Application (SPA)**
- **Why**: Better UX, no page reloads, real-time updates
- **Implementation**: Vanilla JavaScript (no framework overhead)

### 3. **Docker Containerization**
- **Why**: Consistent deployment, easy scaling, isolated environment
- **Configuration**: Single service with volume mounts for dev

### 4. **In-Memory History Storage**
- **Why**: Simple, fast, no database needed for POC
- **Limitation**: Lost on restart (future: Redis/PostgreSQL)

### 5. **WebSocket Support**
- **Why**: Real-time streaming responses
- **Status**: Optional (implemented but not activated)

### 6. **Grid Layout CSS**
- **Why**: Responsive, flexible, modern
- **Alternative**: Flexbox (less suited for 2D layouts)

## 📊 Component Dependencies

### Backend Dependencies
```
app.py
├── fastapi (web framework)
├── uvicorn (ASGI server)
├── pydantic (validation)
├── websockets (real-time)
└── Parent modules:
    ├── or_llm_eval_async_resilient
    │   ├── initialize_clients()
    │   ├── async_query_llm()
    │   └── MODEL_PRESETS
    └── utils (helper functions)
```

### Frontend Dependencies
```
index.html
├── style.css (styling)
└── script.js (logic)
    ├── Fetch API (HTTP requests)
    ├── WebSocket API (optional)
    └── DOM Manipulation
```

### Docker Dependencies
```
docker-compose.yml
├── Dockerfile (image build)
├── .env (environment)
├── requirements.txt (Python packages)
└── Parent context (source code)
```

## 🚀 Entry Points

### Development Mode
```bash
# Direct Python execution
cd web_interface
python app.py

# Runs on: http://localhost:8000
# Requires: Manual dependency installation
# Best for: Development and debugging
```

### Production Mode
```bash
# Docker Compose
cd web_interface
docker-compose up -d

# Runs on: http://localhost:8000
# Requires: Docker Desktop
# Best for: Production and testing
```

### Script-Based Start
```bash
# Automated startup
./start.sh              # Linux/Mac
.\start.ps1             # Windows

# Features: Validation, error checking, colorized output
```

## 🔒 Security Considerations

### API Key Management
- **Storage**: `.env` file (never committed)
- **Access**: Environment variables only
- **Validation**: Checked at startup

### CORS Configuration
- **Current**: Disabled (local development)
- **Production**: Configure allowed origins in `app.py`

### Input Validation
- **Backend**: Pydantic models validate all inputs
- **Frontend**: Basic HTML5 validation
- **Sanitization**: HTML escaping in JavaScript

### Docker Security
- **Non-root user**: Not configured (should add)
- **Read-only volumes**: Data directory mounted as `:ro`
- **Network isolation**: Custom bridge network

## 📈 Performance Characteristics

### Response Times
- **API call**: 2-10 seconds (depends on AI model)
- **Static files**: < 50ms
- **Health check**: < 10ms

### Concurrency
- **Framework**: Async/await (FastAPI + uvicorn)
- **Max concurrent**: Limited by AI API rate limits
- **Workers**: 1 (configurable in docker-compose)

### Resource Usage
- **Memory**: ~200MB base + AI API overhead
- **CPU**: Low (mostly I/O bound)
- **Disk**: ~500MB Docker image

## 🧪 Testing Strategy

### Manual Testing
```bash
# Health check
curl http://localhost:8000/health

# Get models
curl http://localhost:8000/api/models

# Submit query
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Test", "model": "deepseek-free"}'
```

### Browser Testing
- Open browser DevTools (F12)
- Monitor Network tab for API calls
- Check Console for JavaScript errors
- Test responsive design (mobile view)

## 🔄 Update Workflow

### Code Changes
1. Edit files in `web_interface/` or parent directory
2. Changes auto-reload (volume mounts active)
3. Or restart: `docker-compose restart`

### Dependency Changes
1. Update `requirements.txt`
2. Rebuild image: `docker-compose build`
3. Restart: `docker-compose up -d`

### Configuration Changes
1. Update `.env` file
2. Restart: `docker-compose restart`

## 📊 File Size Summary

| File | Lines | Size | Purpose |
|------|-------|------|---------|
| app.py | 294 | ~12KB | Backend logic |
| index.html | 87 | ~4KB | UI structure |
| style.css | 366 | ~10KB | Styling |
| script.js | 290 | ~11KB | Frontend logic |
| Dockerfile | 42 | ~1KB | Container image |
| docker-compose.yml | 47 | ~1.5KB | Orchestration |
| README.md | 450+ | ~28KB | Documentation |
| requirements.txt | 15 | ~400B | Dependencies |

**Total Source Code**: ~1,100 lines  
**Total Documentation**: ~650 lines  
**Docker Image Size**: ~500MB

## 🎯 Future Enhancements

### Planned Features
- [ ] Database integration (PostgreSQL/MongoDB)
- [ ] User authentication (JWT tokens)
- [ ] Real-time streaming (activate WebSocket)
- [ ] Export history (PDF, JSON, CSV)
- [ ] Advanced visualization (charts, graphs)
- [ ] Multi-language support (i18n)
- [ ] Dark mode toggle
- [ ] Rate limiting and caching

### Scalability Improvements
- [ ] Horizontal scaling (multiple containers)
- [ ] Load balancer (nginx/traefik)
- [ ] Redis for session storage
- [ ] Message queue for async processing
- [ ] CDN for static files

## 📞 Maintenance Notes

### Regular Updates
- Update Python dependencies monthly
- Update Docker base image quarterly
- Review security advisories weekly
- Monitor API usage and costs daily

### Backup Strategy
- Conversation history: Implement persistent storage
- Configuration: Keep `.env` in secure location
- Code: Git version control

### Monitoring Checklist
- [ ] Health endpoint returns 200 OK
- [ ] Docker container running (no restarts)
- [ ] API keys valid and not expired
- [ ] Disk space sufficient (> 1GB free)
- [ ] Memory usage normal (< 80%)
- [ ] No errors in logs

---

**Document Version**: 1.0  
**Last Updated**: February 11, 2026  
**Maintained By**: OR LLM Agent Team
