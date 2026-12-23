# Script de demonstration pour les Etapes 6 et 7 (TP3)
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  DEMONSTRATION MLOPS : ETAPES 6 & 7 (SERVING HTTP & SIGNATURE) " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host ""

# Verification du serveur d'inference sur le port 8000
$port8000 = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if (-not $port8000) {
    Write-Host "[!] Le serveur sur le port 8000 n'est pas demarre." -ForegroundColor Yellow
    Write-Host "    Pour le demarrer, lancez dans un autre terminal :" -ForegroundColor Yellow
    Write-Host "    `$env:PATH = `"`$PWD\.venv\Scripts;`$env:PATH`"" -ForegroundColor Gray
    Write-Host "    mlflow models serve -m 'models:/fraude@production' -p 8000 --env-manager local" -ForegroundColor Gray
    exit 1
}

Write-Host "[OK] Serveur d'inference actif sur http://127.0.0.1:8000" -ForegroundColor Green
Write-Host ""

# -----------------------------------------------------------------------------
# ETAPE 6 : Appel avec requete VALIDE
# -----------------------------------------------------------------------------
Write-Host "--- ETAPE 6 : Appel avec une requete VALIDE ---" -ForegroundColor Yellow
Write-Host "Envoi du payload : { montant: 8500.0, anciennete: 3, freq_24h: 9, nuit: 1 }" -ForegroundColor Gray

$corpsValide = @{ dataframe_records = @(
    @{ montant = 8500.0; anciennete = 3; freq_24h = 9; nuit = 1 }
) } | ConvertTo-Json -Depth 5

try {
    $resValide = Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/invocations" -ContentType "application/json" -Body $corpsValide
    Write-Host "-> Reponse du modele (HTTP 200) :" -ForegroundColor Green
    $resValide | ConvertTo-Json
    Write-Host "-> Explication : Le modele promu (@production) repond en HTTP sans code serveur specifique." -ForegroundColor Cyan
} catch {
    Write-Host "Erreur lors de l'appel valide : $_" -ForegroundColor Red
}

Write-Host ""

# -----------------------------------------------------------------------------
# ETAPE 7 : Appel avec requete INVALIDE (Colonnes manquantes)
# -----------------------------------------------------------------------------
Write-Host "--- ETAPE 7 : Verification de la SIGNATURE (Requete INVALIDE) ---" -ForegroundColor Yellow
Write-Host "Envoi d'un payload incomplet : { montant: 8500.0, anciennete: 3 } (freq_24h et nuit manquants)" -ForegroundColor Gray

$corpsInvalide = @{ dataframe_records = @(
    @{ montant = 8500.0; anciennete = 3 }
) } | ConvertTo-Json -Depth 5

try {
    $resInvalide = Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/invocations" -ContentType "application/json" -Body $corpsInvalide
    Write-Host "Requete acceptee de maniere inattendue : $resInvalide" -ForegroundColor Red
} catch {
    Write-Host "-> Rejet automatique par MLflow (HTTP 400 Bad Request) :" -ForegroundColor Green
    Write-Host $_.ErrorDetails.Message -ForegroundColor Magenta
    Write-Host ""
    Write-Host "-> Explication : La signature MLflow a bloque la requete des l'entree car les colonnes requises etaient absentes." -ForegroundColor Cyan
}

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  FIN DE LA DEMONSTRATION" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
