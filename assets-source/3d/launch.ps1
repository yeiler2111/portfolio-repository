# Lanza una GPU spot, sube el pipeline y lo arranca. Cuesta dinero: ver README.md.
#   .\assets-source\3d\launch.ps1 -Piece hero-stack      # piloto
#   .\assets-source\3d\launch.ps1                        # todas las piezas
# Sin rol de instancia: la máquina no tiene ninguna credencial de AWS ni de GitHub.
param(
    [string]$Piece = "",
    [string]$InstanceType = "g6e.xlarge",
    [string]$MaxPrice = "2.0",
    [string]$Ami = "ami-012ba162b9cd2729c",
    [string]$AwsProfile = "dead-zombi",
    [string]$Region = "us-east-1"
)
$ErrorActionPreference = "Stop"
if ($Piece -notmatch '^[a-z0-9-]*$') { throw "Id de pieza no válido" }
$aws = @("--profile", $AwsProfile, "--region", $Region)
function Assert-Ok($what) { if ($LASTEXITCODE -ne 0) { throw "Falló: $what" } }

$state = Join-Path $env:LOCALAPPDATA "portfolio-3d"
if (Test-Path "$state\run.json") { throw "Ya hay una ejecución abierta. Ciérrala con fetch.ps1 -Stop" }
New-Item -ItemType Directory -Force $state | Out-Null
$key = "$state\key"
Remove-Item "$key", "$key.pub" -ErrorAction SilentlyContinue
cmd /c "ssh-keygen -q -t ed25519 -N """" -C portfolio-3d -f ""$key"""
Assert-Ok "ssh-keygen"

# SSH abierto solo para la IP pública actual; fetch.ps1 -Stop borra el grupo.
$ip = (Invoke-RestMethod https://checkip.amazonaws.com).Trim()
$vpc = aws ec2 describe-vpcs @aws --filters Name=is-default,Values=true --query "Vpcs[0].VpcId" --output text
Assert-Ok "describe-vpcs"
$sg = aws ec2 create-security-group @aws --group-name "portfolio-3d-$(Get-Date -Format yyyyMMddHHmmss)" --description "Portfolio 3D, temporal" --vpc-id $vpc --query GroupId --output text
Assert-Ok "create-security-group"
# Se guarda ya: si algo falla después, fetch.ps1 -Stop sabe qué limpiar.
$run = @{ sg = $sg; id = ""; ip = ""; profile = $AwsProfile; region = $Region }
$run | ConvertTo-Json | Out-File "$state\run.json" -Encoding ascii
aws ec2 authorize-security-group-ingress @aws --group-id $sg --protocol tcp --port 22 --cidr "$ip/32" | Out-Null
Assert-Ok "authorize-security-group-ingress"

# Tope duro: se apaga a los 120 min y apagar equivale a terminar y borrar el disco.
$pub = (Get-Content "$key.pub" -Raw).Trim()
$userData = "#!/bin/bash`nshutdown -h +120`ninstall -d -m 700 -o ubuntu -g ubuntu /home/ubuntu/.ssh`necho '$pub' >> /home/ubuntu/.ssh/authorized_keys`nchown ubuntu:ubuntu /home/ubuntu/.ssh/authorized_keys`nchmod 600 /home/ubuntu/.ssh/authorized_keys`n"
[IO.File]::WriteAllText("$state\user-data.sh", $userData)
# En archivos: PowerShell 5.1 se come las comillas del JSON al pasarlo a un .exe.
[IO.File]::WriteAllText("$state\market.json", (@{ MarketType = "spot"; SpotOptions = @{ MaxPrice = $MaxPrice; SpotInstanceType = "one-time"; InstanceInterruptionBehavior = "terminate" } } | ConvertTo-Json -Depth 4))
[IO.File]::WriteAllText("$state\disk.json", '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":200,"VolumeType":"gp3","DeleteOnTermination":true}}]')

$id = aws ec2 run-instances @aws --image-id $Ami --instance-type $InstanceType --count 1 `
    --security-group-ids $sg --associate-public-ip-address `
    --instance-initiated-shutdown-behavior terminate `
    --instance-market-options "file://$state\market.json" `
    --block-device-mappings "file://$state\disk.json" `
    --metadata-options "HttpTokens=required,HttpEndpoint=enabled" `
    --tag-specifications "ResourceType=instance,Tags=[{Key=Project,Value=dead-zombi},{Key=Name,Value=portfolio-3d}]" `
    --user-data "file://$state\user-data.sh" --query "Instances[0].InstanceId" --output text
Assert-Ok "run-instances"
$run.id = $id
$run | ConvertTo-Json | Out-File "$state\run.json" -Encoding ascii
Write-Host "Instancia $id (se termina sola a los 120 min)"

aws ec2 wait instance-running @aws --instance-ids $id
Assert-Ok "wait instance-running"
$run.ip = aws ec2 describe-instances @aws --instance-ids $id --query "Reservations[0].Instances[0].PublicIpAddress" --output text
$run | ConvertTo-Json | Out-File "$state\run.json" -Encoding ascii

$ssh = @("-i", $key, "-o", "StrictHostKeyChecking=accept-new", "-o", "UserKnownHostsFile=$state\known_hosts", "-o", "ConnectTimeout=10", "-o", "LogLevel=ERROR")
$target = "ubuntu@$($run.ip)"
$ready = $false
for ($i = 0; $i -lt 30 -and -not $ready; $i++) {
    $ErrorActionPreference = "Continue"
    ssh @ssh $target "mkdir -p p3d"
    $ready = $LASTEXITCODE -eq 0
    $ErrorActionPreference = "Stop"
    if (-not $ready) { Start-Sleep 10 }
}
if (-not $ready) { throw "La instancia no respondió por SSH. Ciérrala con fetch.ps1 -Stop" }
scp @ssh "$PSScriptRoot\bootstrap.sh" "$PSScriptRoot\worker.py" "$PSScriptRoot\render.py" "$PSScriptRoot\pieces.json" "${target}:p3d/"
Assert-Ok "scp"
ssh @ssh $target "sed -i 's/\r$//' p3d/*; nohup bash p3d/bootstrap.sh $Piece > p3d/run.log 2>&1 < /dev/null &"
Assert-Ok "arranque"
Write-Host "En marcha. Progreso y resultados: .\assets-source\3d\fetch.ps1"
