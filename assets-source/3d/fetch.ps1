# Muestra el progreso y, si terminó, descarga los resultados en assets-source/3d/out.
#   fetch.ps1          progreso, o descarga si ya acabó
#   fetch.ps1 -Stop    termina la instancia y borra el grupo de seguridad
param([switch]$Stop)
$ErrorActionPreference = "Stop"
$state = Join-Path $env:LOCALAPPDATA "portfolio-3d"
if (-not (Test-Path "$state\run.json")) { Write-Host "No hay ninguna ejecución abierta."; return }
$run = Get-Content "$state\run.json" -Raw | ConvertFrom-Json
$aws = @("--profile", $run.profile, "--region", $run.region)

if ($Stop) {
    if ($run.id) {
        aws ec2 terminate-instances @aws --instance-ids $run.id | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "No se pudo terminar $($run.id). Revísalo en la consola de AWS." }
        aws ec2 wait instance-terminated @aws --instance-ids $run.id
        if ($LASTEXITCODE -ne 0) { throw "$($run.id) sigue sin terminar. Repite fetch.ps1 -Stop." }
    }
    aws ec2 delete-security-group @aws --group-id $run.sg | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "No se pudo borrar el grupo $($run.sg)." }
    Remove-Item $state -Recurse -Force
    Write-Host "Instancia terminada y grupo de seguridad borrado."
    return
}

$ssh = @("-i", "$state\key", "-o", "UserKnownHostsFile=$state\known_hosts", "-o", "ConnectTimeout=10", "-o", "LogLevel=ERROR")
$target = "ubuntu@$($run.ip)"
ssh @ssh $target "tail -n 15 p3d/run.log; echo; cat p3d/out/DONE 2>/dev/null || echo 'En proceso'"
if ($LASTEXITCODE -ne 0) { throw "No responde por SSH (¿spot interrumpida o pasaron los 120 min?). Cierra con -Stop." }
ssh @ssh $target "test -f p3d/out/DONE"
if ($LASTEXITCODE -eq 0) {
    scp @ssh -r "${target}:p3d/out" "$PSScriptRoot"
    if ($LASTEXITCODE -ne 0) { throw "Falló la descarga; la instancia sigue encendida." }
    Write-Host "Descargado en $PSScriptRoot\out. Cuando lo revises: fetch.ps1 -Stop"
}
