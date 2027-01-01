param(
    [ValidateSet("traffic", "high-latency", "reset-latency", "crash")]
    [string]$Scenario = "traffic",
    [string]$BaseUrl = "http://localhost:8000",
    [int]$Requests = 25,
    [int]$LatencyMs = 800
)

Write-Host "Running SentinelOps SRE drill: $Scenario against $BaseUrl" -ForegroundColor Cyan

switch ($Scenario) {
    "traffic" {
        for ($i = 1; $i -le $Requests; $i++) {
            $body = @{
                title    = "Drill incident #$i"
                service  = "payments-api"
                severity = "SEV3"
                summary  = "Generated during local observability traffic drill"
            } | ConvertTo-Json
            Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/v1/incidents" -ContentType "application/json" -Body $body | Out-Null
            Invoke-RestMethod -Method Get -Uri "$BaseUrl/api/v1/incidents" | Out-Null
        }
        Write-Host "Sent $($Requests * 2) API requests. Check Grafana/Prometheus!" -ForegroundColor Green
    }
    "high-latency" {
        Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/v1/chaos/latency?ms=$LatencyMs"
        Write-Host "Injected ${LatencyMs}ms latency. Generating traffic to trigger SentinelOpsHighLatencyP95..." -ForegroundColor Yellow
        for ($i = 1; $i -le $Requests; $i++) {
            Invoke-RestMethod -Method Get -Uri "$BaseUrl/api/v1/incidents" | Out-Null
        }
    }
    "reset-latency" {
        Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/v1/chaos/latency?ms=0"
        Write-Host "Artificial latency reset to 0ms." -ForegroundColor Green
    }
    "crash" {
        Write-Host "Triggering container process crash (Docker/K8s should auto-restart)..." -ForegroundColor Red
        try {
            Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/v1/chaos/crash"
        } catch {
            Write-Host "Process exited as expected. Watch 'docker ps' or 'kubectl get pods -w' for recovery." -ForegroundColor Yellow
        }
    }
}
