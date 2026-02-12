# OR LLM Agent - Web Interface

A modern web interface for the OR (Operations Research) LLM Agent that allows users to interact with AI models for optimization and reasoning tasks. This interface displays the complete thinking process and AI responses in real-time.

## 🌟 Features

- **Interactive Query Interface**: Submit optimization and reasoning questions through a user-friendly web interface
- **Thinking Process Visualization**: View the complete reasoning steps and thought process of AI models
- **Multiple Model Support**: Choose from various AI models (DeepSeek, Claude, GPT-4, O3-Mini)
- **Real-time Responses**: Get immediate feedback with streaming responses
- **Conversation History**: Track all previous queries and responses
- **Docker Support**: Easy deployment with Docker and docker-compose
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## 📁 Project Structure

```
web_interface/
├── app.py                  # FastAPI backend application
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker Compose configuration
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── README.md             # This file
└── static/
    ├── index.html        # Main HTML interface
    ├── style.css         # Styling
    └── script.js         # Frontend JavaScript
```

## 🚀 Quick Start

### Option 1: Using Docker (Recommended)

1. **Set up environment variables**:
   ```bash
   cd web_interface
   cp .env.example .env
   # Edit .env and add your API keys
   ```

2. **Build and run with Docker Compose**:
   ```bash
   docker-compose up --build
   ```

3. **Access the interface**:
   Open your browser and navigate to `http://localhost:8000`

### Option 2: Local Development

1. **Install dependencies**:
   ```bash
   cd web_interface
   pip install -r requirements.txt
   ```

2. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Access the interface**:
   Open your browser and navigate to `http://localhost:8000`

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the `web_interface` directory with the following variables:

```env
# Required: API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
OPENROUTER_API_KEY=sk-or-v1-...

# Optional: Gurobi Configuration
GRB_LICENSE_FILE=/path/to/gurobi.lic
GUROBI_CS_MANAGER=https://your-gurobi-server.com

# Optional: Application Settings
LOG_LEVEL=info
WORKERS=1
HOST=0.0.0.0
PORT=8000
```

### Model Configuration

The interface supports multiple AI models:

- **deepseek-free**: DeepSeek with reasoning capabilities (free tier)
- **claude-sonnet**: Claude Sonnet (Anthropic)
- **gpt-4**: GPT-4 (OpenAI)
- **o3-mini**: O3-Mini (OpenAI)
- **pony-alpha**: Pony Alpha (OpenRouter)

Models are configured in the parent `or_llm_eval_async_resilient.py` file.

## 📖 Usage

### Making a Query

1. **Select a model** from the dropdown menu
2. **Configure settings**:
   - Enable/disable reasoning mode
   - Adjust temperature (0.0-2.0)
   - Set max tokens (100-8000)
3. **Enter your question** in the text area
4. **Click "Submit Query"** or press `Ctrl+Enter`

### Example Queries

**Optimization Problem**:
```
Formulate a linear programming model to minimize transportation costs 
for shipping products from 3 warehouses to 4 retail stores. 
Include constraints for supply and demand.
```

**Reasoning Task**:
```
Solve the following optimization problem step by step:
Maximize: 3x + 2y
Subject to: x + y ≤ 10, 2x + y ≤ 15, x ≥ 0, y ≥ 0
```

### Understanding the Response

The interface shows three main sections:

1. **Response**: The AI's answer to your query
2. **Thinking Process**: Step-by-step reasoning (for models that support it)
3. **Conversation History**: Previous queries and responses

## 🐳 Docker Deployment

### Building the Image

```bash
cd web_interface
docker build -t or-llm-web:latest .
```

### Running with Docker

```bash
docker run -d \
  --name or-llm-web \
  -p 8000:8000 \
  --env-file .env \
  or-llm-web:latest
```

### Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up --build -d
```

### Docker Compose Features

- **Health checks**: Automatic container health monitoring
- **Auto-restart**: Containers restart on failure
- **Volume mounting**: Source code mounted for development
- **Network isolation**: Services run in isolated network
- **Environment management**: Easy configuration via .env file

## 🔌 API Endpoints

The FastAPI backend provides the following endpoints:

### Query Endpoints

- `POST /api/query`: Submit a query and get AI response
  ```json
  {
    "question": "Your question here",
    "model": "deepseek-free",
    "enable_reasoning": true,
    "temperature": 0.7,
    "max_tokens": 4000
  }
  ```

- `GET /api/models`: Get list of available models

- `GET /api/history`: Get conversation history

- `DELETE /api/history`: Clear conversation history

### System Endpoints

- `GET /health`: Health check endpoint
- `GET /`: Main web interface
- `WS /ws`: WebSocket endpoint for real-time updates (optional)

## 🎨 Customization

### Styling

Edit `static/style.css` to customize the appearance:
- Colors: Modify CSS variables in `:root`
- Layout: Adjust grid templates in `.main-content`
- Components: Update individual component styles

### Behavior

Edit `static/script.js` to customize functionality:
- API calls: Modify fetch requests
- Response formatting: Update `formatResponse()` function
- UI updates: Customize display functions

### Backend Logic

Edit `app.py` to customize backend behavior:
- Model integration: Update `async_query_llm()` calls
- Response processing: Modify result handling
- New endpoints: Add FastAPI routes

## 🧪 Testing

### Test the API

```bash
# Health check
curl http://localhost:8000/health

# Get models
curl http://localhost:8000/api/models

# Submit query
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is linear programming?",
    "model": "deepseek-free",
    "enable_reasoning": true
  }'
```

### Browser Testing

1. Open browser developer console (F12)
2. Monitor network requests
3. Check for JavaScript errors
4. Test responsive design (mobile view)

## 📊 Monitoring

### Docker Logs

```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f or-llm-web

# View last 100 lines
docker-compose logs --tail=100 or-llm-web
```

### Health Checks

The interface includes automatic health monitoring:
- **Status indicator**: Shows connection status in footer
- **Docker health check**: Runs every 30 seconds
- **API health endpoint**: `/health` for external monitoring

## 🛠️ Troubleshooting

### Common Issues

**Port already in use**:
```bash
# Change port in docker-compose.yml or use:
docker-compose -p or-llm-custom up
```

**API keys not working**:
- Verify `.env` file is in correct location
- Check API key format
- Ensure no extra spaces or quotes

**Models not loading**:
- Check parent directory structure
- Verify `or_llm_eval_async_resilient.py` exists
- Review Python import paths

**Build failures**:
```bash
# Clean build
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

### Debug Mode

Enable debug mode for more detailed logging:

```bash
# In .env file
LOG_LEVEL=debug

# Or in docker-compose.yml
environment:
  - LOG_LEVEL=debug
```

## 🔒 Security Considerations

- **API Keys**: Never commit `.env` file to version control
- **CORS**: Configure appropriate CORS settings for production
- **HTTPS**: Use reverse proxy (nginx) with SSL in production
- **Rate Limiting**: Implement rate limiting for public deployments
- **Authentication**: Add user authentication for sensitive deployments

## 📝 Development

### Adding New Features

1. **New API endpoint**: Add route in `app.py`
2. **New UI component**: Update HTML, CSS, and JavaScript
3. **New model**: Add to `MODEL_PRESETS` in parent files
4. **New configuration**: Add to `.env.example` and documentation

### Code Style

- Python: Follow PEP 8 guidelines
- JavaScript: Use ES6+ features
- CSS: Use BEM naming convention
- HTML: Semantic HTML5 tags

## 📄 License

This project is part of the OR LLM Agent system. See parent directory for license information.

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review parent project documentation
- Open an issue on GitHub

## 🎯 Roadmap

Future enhancements:
- [ ] Real-time streaming responses via WebSocket
- [ ] Multi-user support with authentication
- [ ] Export conversation history (PDF, JSON)
- [ ] Advanced visualization of optimization problems
- [ ] Integration with Gurobi for live solving
- [ ] Voice input support
- [ ] Dark mode toggle
- [ ] Mobile app version

---

**Version**: 1.0.0  
**Last Updated**: February 2026
