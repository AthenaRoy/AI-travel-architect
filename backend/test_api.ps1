# Save this as test_api.ps1 or just run in PowerShell

# 1. Set the input data
$body = @{
    destination = "Paris"     # change to whatever destination you want
    style       = "Adventure" # change to any style like "Foodie", "Relax"
} | ConvertTo-Json

# 2. Send POST request to FastAPI
try {
    $response = Invoke-RestMethod -Uri "http://127.0.0.1:8000/generate" -Method Post -Body $body -ContentType "application/json"
    Write-Host "API Response:"
    $response | ConvertTo-Json -Depth 5  # pretty-print JSON
} catch {
    Write-Host "Error connecting to backend:" $_.Exception.Message
}