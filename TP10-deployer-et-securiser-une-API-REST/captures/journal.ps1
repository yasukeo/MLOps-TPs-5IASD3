# Execute des commandes et enregistre "PS ...> commande" + sortie dans captures\<nom>.txt
# Usage : . .\captures\journal.ps1 ; Journal 'etape07_docker' @('docker ps', 'Invoke-RestMethod ...')
function Journal {
    param([string]$Nom, [string[]]$Commandes, [string]$Dossier = (Get-Location).Path)
    $sortie = Join-Path $PSScriptRoot "$Nom.txt"
    $invite = 'PS ' + ($Dossier -replace '^.*\\MLFlow\\', 'C:\...\MLFlow\') + '>'
    $texte = foreach ($c in $Commandes) {
        # "texte affiche|||commande executee" : affiche la commande du sujet, execute sa version filtree
        $affiche, $execute = if ($c -match '\|\|\|') { $c -split '\|\|\|', 2 } else { $c, $c }
        $invite = 'PS ' + ((Get-Location).Path -replace '^.*\\MLFlow\\', 'C:\...\MLFlow\') + '>'   # invite a jour apres un cd
        "$invite $affiche"
        try { Invoke-Expression $execute 2>&1 | Out-String -Width 160 | ForEach-Object { $_.TrimEnd() } }
        catch { $_.Exception.Message }
        ''
    }
    ($texte -join "`n").TrimEnd() | Set-Content -Encoding utf8 $sortie
    Get-Content $sortie
}
