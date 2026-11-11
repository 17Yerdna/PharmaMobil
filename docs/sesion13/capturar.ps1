param([Parameter(Mandatory=$true)][ValidatePattern('^[a-z0-9_-]+$')][string]$Nombre)
$ErrorActionPreference = 'Stop'
$adbS13 = 'C:\Users\andre\AppData\Local\Android\Sdk\platform-tools\adb.exe'
$nombreAvdS13 = & $adbS13 -s emulator-5554 emu avd name
if (($nombreAvdS13 -join '') -notmatch 'Medium_Phone') { throw 'El destino no es Medium Phone' }
$rutaS13 = Join-Path $PSScriptRoot ('capturas\' + $Nombre + '.png')
$procS13 = Start-Process -FilePath $adbS13 -ArgumentList '-s','emulator-5554','exec-out','screencap','-p' -RedirectStandardOutput $rutaS13 -NoNewWindow -Wait -PassThru
if ($procS13.ExitCode -ne 0 -or (Get-Item $rutaS13).Length -lt 1000) { throw 'Captura fallida' }
Get-Item $rutaS13 | Select-Object Name,Length
