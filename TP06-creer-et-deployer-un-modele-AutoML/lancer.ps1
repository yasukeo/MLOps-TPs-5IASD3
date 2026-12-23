# Ouvre la commande dans une fenetre PowerShell visible, environnement active,
# et copie la sortie dans logs\<Log>.log pour pouvoir la relire.
param([string]$Titre, [string]$Commande, [string]$Log = "", [switch]$SansVenv)
$host.UI.RawUI.WindowTitle = $Titre
Set-Location $PSScriptRoot
$env:MLFLOW_DISABLE_AGENT_HINT = "1"
if (-not $SansVenv) {
    Write-Host "PS> ..\tp5\.venv\Scripts\Activate.ps1" -ForegroundColor Yellow
    . ..\tp5\.venv\Scripts\Activate.ps1
}
Write-Host "PS> $Commande" -ForegroundColor Yellow
if ($Log) {
    New-Item -ItemType Directory -Force logs | Out-Null
    $fichier = "logs\$Log.log"
    Set-Content -Path $fichier -Value "" -Encoding utf8
    Invoke-Expression "$Commande 2>&1" | ForEach-Object { "$_" } | ForEach-Object {
        $_
        Add-Content -Path $fichier -Value $_ -Encoding utf8
    }
} else {
    Invoke-Expression $Commande
}
Write-Host "`n[termine - la fenetre reste ouverte]" -ForegroundColor Green
