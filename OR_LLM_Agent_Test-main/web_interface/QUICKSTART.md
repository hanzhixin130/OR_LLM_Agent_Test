# 🚀 Quick Start Guide - OR LLM Agent Web Interface

Get up and running in 5 minutes!

## Prerequisites

- Docker Desktop installed ([Download here](https://www.docker.com/products/docker-desktop))
- API keys for at least one of:
  - OpenAI API key
  - Anthropic API key
  - OpenRouter API key

## Step 1: Setup Environment

Navigate to the web_interface folder and create your environment file:

**Windows PowerShell:**
```powershell
cd OR_LLM_Agent_Test-main\web_interface
Copy-Item .env.example .env
```

**Linux/Mac:**
```bash
cd OR_LLM_Agent_Test-main/web_interface
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
OPENAI_API_KEY=sk-your-key-here
ANTHROPIC_API_KEY=sk-ant-your-key-here
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

## Step 2: Start the Application

Make sure you're in the `web_interface` directory:

```powershell
# Verify your current location
pwd

# If not in web_interface, navigate there
cd "C:\Users\5098171\OneDrive - MyFedEx\Projects DW\GEN AI\OR_LLM_Agent_JH-Deepseek\OR_LLM_Agent_Test-main\web_interface"

# Or use relative path from OR_LLM_Agent_JH-Deepseek directory
cd OR_LLM_Agent_Test-main\web_interface

# Verify start.ps1 exists
ls start.ps1
```

### Using Windows PowerShell:
```powershell
.\start.ps1
```

**Note**: If you get a script execution error, you may need to allow script execution:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Using Linux/Mac:
```bash
chmod +x start.sh
./start.sh
```

**Alternative: Run Docker Directly (if scripts don't work)**
```powershell
# Make sure you're in web_interface directory
docker-compose up --build -d
```

That's it! The script will:
- Build the Docker image
- Start the container
- Make the interface available at http://localhost:8000

## Step 3: Access the Interface

Open your browser and go to:
```
http://localhost:8000
```

## Step 4: Try It Out

1. Select a model (e.g., "DeepSeek Free")
2. Enter a question like:
   ```
   Formulate a linear programming model to maximize profit 
   from producing two products with limited resources.
   ```
3. Click "Submit Query"
4. View the AI response and thinking process!

## Common Commands

**View logs:**
```powershell
# Windows PowerShell
.\start.ps1 logs

# Linux/Mac
./start.sh logs
```

**Stop the application:**
```powershell
# Windows PowerShell
.\start.ps1 down

# Linux/Mac
./start.sh down
```

**Restart after code changes:**
```powershell
# Windows PowerShell
.\start.ps1 restart

# Linux/Mac
./start.sh restart
```

## Troubleshooting

**".\start.ps1 is not recognized" error?**
- Make sure you're in the correct directory:
  ```powershell
  pwd  # Check current directory
  cd "C:\Users\5098171\OneDrive - MyFedEx\Projects DW\GEN AI\OR_LLM_Agent_JH-Deepseek\OR_LLM_Agent_Test-main\web_interface"
  ```
- Verify the file exists:
  ```powershell
  ls start.ps1
  ```
- Run with full path if needed:
  ```powershell
  & ".\start.ps1"
  ```
- **Or skip the script and use Docker directly:**
  ```powershell
  docker-compose up --build -d
  ```

**PowerShell script execution error?**
- Run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- Then try `.\start.ps1` again
- **Or use Docker directly:** `docker-compose up --build -d`

**Port 8000 already in use?**
- Stop other applications using port 8000
- Or edit `docker-compose.yml` to change the port

**API keys not working?**
- Make sure there are no extra spaces in your `.env` file
- Verify your API keys are valid
- Check that the `.env` file is in the `web_interface` directory

**Docker not starting?**
- Make sure Docker Desktop is running
- Try `docker ps` to verify Docker is working
- On Windows, ensure WSL 2 backend is enabled in Docker Desktop settings

## Need Help?

- Check the full [README.md](README.md) for detailed documentation
- Review the troubleshooting section
- Check Docker logs: `docker-compose logs -f`

## What's Next?

- Try different AI models
- Explore the thinking process visualization
- Check out the conversation history
- Experiment with different optimization problems

---

**Happy optimizing! 🎯**
