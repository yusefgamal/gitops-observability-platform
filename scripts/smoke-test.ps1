$ErrorActionPreference = "Stop"

$baseUrl = if ($env:BASE_URL) { $env:BASE_URL } else { "http://localhost:8000" }

Invoke-RestMethod "$baseUrl/health" | Out-Null
Invoke-RestMethod "$baseUrl/ready" | Out-Null
Invoke-RestMethod "$baseUrl/orders" | Out-Null

Write-Host "Smoke test passed for $baseUrl"
