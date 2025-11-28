# Gas Dashboard Management Script
# Run this script to manage Docker containers

param(
    [Parameter(Position=0)]
    [string]$Action = "help"
)

function Show-Header {
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "   GAS MONITORING DASHBOARD MANAGER" -ForegroundColor Cyan
    Write-Host "========================================`n" -ForegroundColor Cyan
}

function Show-Help {
    Show-Header
    Write-Host "Usage:" -ForegroundColor Yellow
    Write-Host "  .\manage.ps1 <command>`n" -ForegroundColor White
    
    Write-Host "Commands:" -ForegroundColor Yellow
    Write-Host "  start       - Start all services" -ForegroundColor Green
    Write-Host "  stop        - Stop all services" -ForegroundColor Red
    Write-Host "  restart     - Restart services" -ForegroundColor Magenta
    Write-Host "  status      - Show container status" -ForegroundColor Cyan
    Write-Host "  logs        - Show logs of all services" -ForegroundColor White
    Write-Host "  logs-node   - Show Node-RED logs" -ForegroundColor White
    Write-Host "  logs-influx - Show InfluxDB logs" -ForegroundColor White
    Write-Host "  logs-grafana- Show Grafana logs" -ForegroundColor White
    Write-Host "  test        - Test data in InfluxDB" -ForegroundColor Blue
    Write-Host "  test-data   - Send test data to InfluxDB" -ForegroundColor Blue
    Write-Host "  ml-predict  - Run ML Predictor (zero-padded)" -ForegroundColor Magenta
    Write-Host "  ml-mocked   - Run ML Predictor (mocked sensors)" -ForegroundColor Cyan
    Write-Host "  deploy      - Show deployment guide" -ForegroundColor Green
    Write-Host "  urls        - Show important URLs" -ForegroundColor Yellow
    Write-Host "  clean       - Remove all (including data)" -ForegroundColor Red
    Write-Host ""
}

function Start-Services {
    Show-Header
    Write-Host "Starting services..." -ForegroundColor Green
    docker compose up -d
    Write-Host "`nServices started!" -ForegroundColor Green
    Show-URLs
}

function Stop-Services {
    Show-Header
    Write-Host "Stopping services..." -ForegroundColor Red
    docker compose down
    Write-Host "`nServices stopped!" -ForegroundColor Green
}

function Restart-Services {
    Show-Header
    Write-Host "Restarting services..." -ForegroundColor Magenta
    docker compose restart
    Write-Host "`nServices restarted!" -ForegroundColor Green
}

function Show-Status {
    Show-Header
    Write-Host "Container Status:`n" -ForegroundColor Cyan
    docker ps --filter "name=nodered" --filter "name=influxdb" --filter "name=grafana"
}

function Show-Logs {
    Show-Header
    Write-Host "Logs (Press Ctrl+C to exit):`n" -ForegroundColor White
    docker compose logs -f
}

function Show-NodeRedLogs {
    Show-Header
    Write-Host "Node-RED Logs (Press Ctrl+C to exit):`n" -ForegroundColor White
    docker logs -f nodered
}

function Show-InfluxLogs {
    Show-Header
    Write-Host "InfluxDB Logs (Press Ctrl+C to exit):`n" -ForegroundColor White
    docker logs -f influxdb
}

function Show-GrafanaLogs {
    Show-Header
    Write-Host "Grafana Logs (Press Ctrl+C to exit):`n" -ForegroundColor White
    docker logs -f grafana
}

function Test-Data {
    Show-Header
    Write-Host "Checking database..." -ForegroundColor Cyan
    
    Write-Host "`n1. List of databases:" -ForegroundColor Yellow
    curl.exe -s "http://localhost:8086/query?q=SHOW+DATABASES"
    
    Write-Host "`n`n2. Number of records in gas_data:" -ForegroundColor Yellow
    curl.exe -G "http://localhost:8086/query" --data-urlencode "db=gasdb" --data-urlencode "q=SELECT COUNT(*) FROM gas_data"
    
    Write-Host "`n`n3. Latest 5 records:" -ForegroundColor Yellow
    curl.exe -G "http://localhost:8086/query" --data-urlencode "db=gasdb" --data-urlencode "q=SELECT * FROM gas_data ORDER BY time DESC LIMIT 5"
    
    Write-Host "`n"
}

function Show-URLs {
    Write-Host "`nImportant URLs:" -ForegroundColor Yellow
    Write-Host "  Node-RED:  http://localhost:1880" -ForegroundColor Green
    Write-Host "  Grafana:   http://localhost:3000 (admin/admin)" -ForegroundColor Green
    Write-Host "  InfluxDB:  http://localhost:8086" -ForegroundColor Green
    Write-Host ""
}

function Clean-All {
    Show-Header
    Write-Host "WARNING: This will DELETE ALL data!" -ForegroundColor Red
    $confirm = Read-Host "Are you sure? (yes/no)"
    
    if ($confirm -eq "yes") {
        Write-Host "`nRemoving containers and volumes..." -ForegroundColor Red
        docker compose down -v
        Write-Host "`nAll removed!" -ForegroundColor Green
    } else {
        Write-Host "`nCancelled." -ForegroundColor Yellow
    }
}

function Send-TestData {
    Show-Header
    Write-Host "Sending test data..." -ForegroundColor Cyan
    & ".\test-data.ps1"
}

function Run-MLPredictor {
    Show-Header
    Write-Host "Starting ML Predictor (Zero-padded)..." -ForegroundColor Magenta
    Write-Host "Warning: Uses zero-padding for missing features (lower accuracy)" -ForegroundColor Yellow
    Write-Host "Make sure you have installed: pip install -r requirements.txt" -ForegroundColor Yellow
    Write-Host ""
    python ml_predictor.py
}

function Run-MLPredictorMocked {
    Show-Header
    Write-Host "Starting ML Predictor (Mocked Sensors)..." -ForegroundColor Cyan
    Write-Host "Info: Uses intelligent mock data for missing sensors (better accuracy)" -ForegroundColor Green
    Write-Host "Make sure you have installed: pip install -r requirements.txt" -ForegroundColor Yellow
    Write-Host ""
    python ml_predictor_mocked.py
}

function Show-DeploymentGuide {
    Show-Header
    Write-Host "Opening Deployment Guide..." -ForegroundColor Green
    if (Test-Path "DEPLOYMENT-GUIDE.md") {
        notepad "DEPLOYMENT-GUIDE.md"
    } else {
        Write-Host "Error: DEPLOYMENT-GUIDE.md not found!" -ForegroundColor Red
    }
}

# Main script logic
switch ($Action.ToLower()) {
    "start" { Start-Services }
    "stop" { Stop-Services }
    "restart" { Restart-Services }
    "status" { Show-Status }
    "logs" { Show-Logs }
    "logs-node" { Show-NodeRedLogs }
    "logs-influx" { Show-InfluxLogs }
    "logs-grafana" { Show-GrafanaLogs }
    "test" { Test-Data }
    "test-data" { Send-TestData }
    "ml-predict" { Run-MLPredictor }
    "ml-mocked" { Run-MLPredictorMocked }
    "deploy" { Show-DeploymentGuide }
    "urls" { Show-URLs }
    "clean" { Clean-All }
    "help" { Show-Help }
    default { 
        Write-Host "Invalid command: $Action`n" -ForegroundColor Red
        Show-Help 
    }
}
