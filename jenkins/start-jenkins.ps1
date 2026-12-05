# Builds and starts the local Jenkins container used to deploy this project.
# Usage:  powershell -File jenkins\start-jenkins.ps1 -ModelDir C:\path\to\folder-with-best_model.keras
param(
    [string]$ModelDir = (Join-Path $PSScriptRoot "..\..\model"),
    [string]$PasswordFile = (Join-Path $PSScriptRoot "..\..\jenkins-admin-password.txt")
)

New-Item -ItemType Directory -Force $ModelDir | Out-Null
$ModelDir = (Resolve-Path $ModelDir).Path

if (-not (Test-Path $PasswordFile)) {
    -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 20 | ForEach-Object { [char]$_ }) |
        Set-Content -NoNewline -Encoding ascii $PasswordFile
}
$password = (Get-Content -Raw $PasswordFile).Trim()

docker build -t plant-disease-jenkins (Join-Path $PSScriptRoot ".")
docker rm -f jenkins 2>$null | Out-Null
docker run -d --name jenkins `
    --restart unless-stopped `
    -p 127.0.0.1:8080:8080 `
    -v plant-disease-jenkins:/var/jenkins_home `
    -v /var/run/docker.sock:/var/run/docker.sock `
    -v "${ModelDir}:/models:ro" `
    -e JENKINS_ADMIN_ID=admin `
    -e JENKINS_ADMIN_PASSWORD=$password `
    plant-disease-jenkins

Write-Host "Jenkins: http://localhost:8080  (user: admin, password in $PasswordFile)"
