$ErrorActionPreference = 'Stop'

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot '.')
$pythonExe = Join-Path $repoRoot '.venv\Scripts\python.exe'
$backendDir = Join-Path $repoRoot 'backend'
$gatewayDir = Join-Path $repoRoot 'flux_gateway'
$frontendDir = Join-Path $repoRoot 'frontend'

function Assert-PathExists {
    param(
        [string]$Path,
        [string]$Description
    )

    if (-not (Test-Path $Path)) {
        throw "$Description not found: $Path"
    }
}

function Stop-ProcessOnPort {
    param(
        [int]$Port,
        [string]$Name
    )

    $connections = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty OwningProcess -Unique

    foreach ($processId in $connections) {
        if ($processId -and $processId -ne 0) {
            $process = Get-Process -Id $processId -ErrorAction SilentlyContinue

            if ($process) {
                Write-Host "Stopping existing $Name process on port $Port (PID $processId)..." -ForegroundColor Yellow
                Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
            }
        }
    }
}

function Start-StackTerminal {
    param(
        [string]$Title,
        [string]$Command
    )

    Start-Process powershell.exe -ArgumentList @(
        '-NoExit',
        '-ExecutionPolicy', 'Bypass',
        '-Command',
        "`$Host.UI.RawUI.WindowTitle = '$Title'; $Command"
    ) | Out-Null
}

Assert-PathExists -Path $pythonExe -Description 'Workspace Python interpreter'
Assert-PathExists -Path $backendDir -Description 'Backend directory'
Assert-PathExists -Path $gatewayDir -Description 'FLUX gateway directory'
Assert-PathExists -Path $frontendDir -Description 'Frontend directory'

Stop-ProcessOnPort -Port 8000 -Name 'backend'
Stop-ProcessOnPort -Port 8001 -Name 'FLUX gateway'
Stop-ProcessOnPort -Port 3000 -Name 'frontend'

$backendCommand = "Set-Location '$backendDir'; & '$pythonExe' -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
$gatewayCommand = "Set-Location '$gatewayDir'; & '$pythonExe' -m uvicorn app.main:app --host 0.0.0.0 --port 8001"
$frontendCommand = "Set-Location '$frontendDir'; npm run dev"

Start-StackTerminal -Title 'AI_proj Backend' -Command $backendCommand
Start-Sleep -Seconds 1
Start-StackTerminal -Title 'AI_proj FLUX Gateway' -Command $gatewayCommand
Start-Sleep -Seconds 1
Start-StackTerminal -Title 'AI_proj Frontend' -Command $frontendCommand

Write-Host 'Started backend, flux_gateway, and frontend in separate PowerShell windows.' -ForegroundColor Green
Write-Host 'Backend: http://127.0.0.1:8000/api/v1/health'
Write-Host 'FLUX gateway: http://127.0.0.1:8001/health'
Write-Host 'Frontend: http://localhost:3000'
Write-Host 'ComfyUI must already be running separately on http://127.0.0.1:8188' -ForegroundColor Yellow
