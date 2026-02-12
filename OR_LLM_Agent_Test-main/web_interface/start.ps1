# Startup script for OR LLM Agent Web Interface (Windows)
param(
    [string]$Action = "up"
)

Write-Host "Starting OR LLM Agent Web Interface Manager" -ForegroundColor Cyan
Write-Host "===========================================" -ForegroundColor Cyan
Write-Host ""

# Check if .env file exists
if (-not (Test-Path .env)) {
    Write-Host "WARNING: .env file not found. Creating from template..." -ForegroundColor Yellow
    if (Test-Path .env.example) {
        Copy-Item .env.example .env
        Write-Host "SUCCESS: Created .env file from template" -ForegroundColor Green
        Write-Host "NOTE: Please edit .env file with your API keys before continuing." -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Opening .env file in notepad..." -ForegroundColor Cyan
        notepad .env
        Write-Host ""
        Write-Host "After editing, run: .\start.ps1 up" -ForegroundColor Cyan
        exit 0
    } else {
        Write-Host "ERROR: .env.example file not found!" -ForegroundColor Red
        exit 1
    }
}

# Check if Docker is installed and running
try {
    $dockerVersion = docker --version 2>$null
    if ($LASTEXITCODE -ne 0) { throw }
    Write-Host "SUCCESS: Docker detected: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Docker is not installed or not running." -ForegroundColor Red
    Write-Host "       Please install Docker Desktop and ensure it is running." -ForegroundColor Yellow
    exit 1
}

# Check if docker-compose is installed
try {
    $composeVersion = docker-compose --version 2>$null
    if ($LASTEXITCODE -ne 0) { throw }
    Write-Host "SUCCESS: Docker Compose detected: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Docker Compose is not installed." -ForegroundColor Red
    Write-Host "       Please install Docker Compose." -ForegroundColor Yellow
    exit 1
}

Write-Host ""

switch ($Action.ToLower()) {
    "up" {
        Write-Host "Building and starting services..." -ForegroundColor Green
        Write-Host "This may take a few minutes on first run..." -ForegroundColor Yellow
        docker-compose up --build -d
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "SUCCESS: Services started successfully!" -ForegroundColor Green
            Write-Host ""
            Write-Host "Access the interface at: http://localhost:8000" -ForegroundColor Cyan
            Write-Host "View logs with: .\start.ps1 logs" -ForegroundColor Cyan
            Write-Host "Stop services with: .\start.ps1 down" -ForegroundColor Cyan
            Write-Host ""
            Write-Host "Waiting for service to be healthy (this may take 10-30 seconds)..." -ForegroundColor Yellow
            Start-Sleep -Seconds 5
            
            # Check if service is responding
            try {
                $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 30
                if ($response.StatusCode -eq 200) {
                    Write-Host "SUCCESS: Service is healthy and ready!" -ForegroundColor Green
                }
            } catch {
                Write-Host "WARNING: Service is starting but not yet responding. Check logs with: .\start.ps1 logs" -ForegroundColor Yellow
            }
        } else {
            Write-Host ""
            Write-Host "ERROR: Failed to start services. Check logs with: .\start.ps1 logs" -ForegroundColor Red
        }
    }
    "down" {
        Write-Host "Stopping services..." -ForegroundColor Yellow
        docker-compose down
        if ($LASTEXITCODE -eq 0) {
            Write-Host "SUCCESS: Services stopped successfully!" -ForegroundColor Green
        }
    }
    "restart" {
        Write-Host "Restarting services..." -ForegroundColor Yellow
        docker-compose down
        docker-compose up --build -d
        if ($LASTEXITCODE -eq 0) {
            Write-Host "SUCCESS: Services restarted successfully!" -ForegroundColor Green
            Write-Host "Access the interface at: http://localhost:8000" -ForegroundColor Cyan
        }
    }
    "logs" {
        Write-Host "Viewing logs (Ctrl+C to exit)..." -ForegroundColor Cyan
        docker-compose logs -f
    }
    "status" {
        Write-Host "Service Status:" -ForegroundColor Cyan
        docker-compose ps
        Write-Host ""
        Write-Host "Testing health endpoint..." -ForegroundColor Cyan
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing
            Write-Host "SUCCESS: Service is healthy!" -ForegroundColor Green
            Write-Host "Response: $($response.Content)" -ForegroundColor Gray
        } catch {
            Write-Host "ERROR: Service is not responding" -ForegroundColor Red
        }
    }
    "clean" {
        Write-Host "Cleaning up Docker resources..." -ForegroundColor Yellow
        docker-compose down -v --remove-orphans
        Write-Host "SUCCESS: Cleanup complete!" -ForegroundColor Green
    }
    default {
        Write-Host "Usage: .\start.ps1 [command]" -ForegroundColor White
        Write-Host ""
        Write-Host "Commands:" -ForegroundColor Cyan
        Write-Host "  up       - Build and start services (default)" -ForegroundColor White
        Write-Host "  down     - Stop services" -ForegroundColor White
        Write-Host "  restart  - Restart services" -ForegroundColor White
        Write-Host "  logs     - View service logs" -ForegroundColor White
        Write-Host "  status   - Check service status" -ForegroundColor White
        Write-Host "  clean    - Clean up all Docker resources" -ForegroundColor White
        Write-Host ""
        Write-Host "Examples:" -ForegroundColor Cyan
        Write-Host "  .\start.ps1           # Start services" -ForegroundColor Gray
        Write-Host "  .\start.ps1 logs      # View logs" -ForegroundColor Gray
        Write-Host "  .\start.ps1 down      # Stop services" -ForegroundColor Gray
    }
}
