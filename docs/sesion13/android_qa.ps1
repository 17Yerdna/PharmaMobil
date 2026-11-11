param(
    [ValidateSet('leer','tocar','escribir','atras')][string]$Accion = 'leer',
    [string]$Texto = '',
    [int]$Indice = 0
)
$ErrorActionPreference = 'Stop'
$adbQaS13 = 'C:\Users\andre\AppData\Local\Android\Sdk\platform-tools\adb.exe'
if (((& $adbQaS13 -s emulator-5554 emu avd name) -join '') -notmatch 'Medium_Phone') {
    throw 'Destino incorrecto: se exige Medium_Phone'
}
if ($Accion -eq 'atras') { & $adbQaS13 -s emulator-5554 shell input keyevent 4; return }
$dumpQaS13 = & $adbQaS13 -s emulator-5554 shell uiautomator dump /sdcard/s13_ui.xml
if ($LASTEXITCODE -ne 0 -or ($dumpQaS13 -join '') -notmatch 'dumped to:') {
    throw 'No hay árbol de UI actual; no se reutiliza una captura anterior'
}
[xml]$uiQaS13 = ((& $adbQaS13 -s emulator-5554 shell cat /sdcard/s13_ui.xml) -join '')
$nodosQaS13 = @($uiQaS13.SelectNodes('//node'))
if ($Accion -eq 'leer') {
    $nodosQaS13 | Where-Object { $_.text -or $_.'content-desc' -or $_.class -eq 'android.widget.EditText' } |
        ForEach-Object { '{0} | {1} | {2} | {3}' -f $(if ($_.password -eq 'true') {'[contraseña]'} else {$_.text}), $_.'content-desc', $_.class, $_.bounds }
    return
}
$candidatosQaS13 = @(if ($Accion -eq 'escribir') {
    @($nodosQaS13 | Where-Object class -eq 'android.widget.EditText')
} else { @($nodosQaS13 | Where-Object { $_.text -eq $Texto -or $_.'content-desc' -eq $Texto }) })
if ($Indice -lt 0 -or $Indice -ge $candidatosQaS13.Count) { throw 'Control no encontrado; inspeccione la UI antes de reintentar' }
$nodoQaS13 = $candidatosQaS13[$Indice]
$coordsQaS13 = [regex]::Matches($nodoQaS13.bounds, '\d+') | ForEach-Object { [int]$_.Value }
$xQaS13 = [int](($coordsQaS13[0] + $coordsQaS13[2]) / 2)
$yQaS13 = [int](($coordsQaS13[1] + $coordsQaS13[3]) / 2)
& $adbQaS13 -s emulator-5554 shell input tap $xQaS13 $yQaS13
if ($Accion -eq 'escribir') {
    # Selección explícita del campo Android y borrado limpio; nunca usa el portapapeles de Windows.
    Start-Sleep -Milliseconds 250
    & $adbQaS13 -s emulator-5554 shell "input keyevent 123 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67 67"
    & $adbQaS13 -s emulator-5554 shell input text $Texto.Replace(' ', '%s')
}
