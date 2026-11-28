# Adds the "Copy text (OCR)" command ("Copiar texto OCR" on Spanish Windows) to Greenshot (ExternalCommand plugin).
# Greenshot rewrites its ini when it exits, so it is closed first and started again.
$ErrorActionPreference = 'Stop'
$ini = Join-Path $env:APPDATA 'Greenshot\Greenshot.ini'
$es = (Get-UICulture).TwoLetterISOLanguageName -eq 'es'
if (-not (Test-Path $ini)) {
    if ($es) { throw "No encuentro $ini. Abre Greenshot una vez y vuelve a intentarlo." }
    throw "Can't find $ini. Open Greenshot once and try again."
}
$script = Join-Path $PSScriptRoot 'greenshot_ocr.py'
$py = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Join-Path (Split-Path (Get-Command python.exe).Source) 'pythonw.exe') }
$name = if ($es) { 'Copiar texto OCR' } else { 'Copy text (OCR)' }

$gs = (Get-Process greenshot -ErrorAction SilentlyContinue | Select-Object -First 1).Path
Get-Process greenshot -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 800
Copy-Item $ini "$ini.bak" -Force

$out = New-Object System.Collections.Generic.List[string]
$skip = "^(Commandline|Argument|RunInbackground)\.$([regex]::Escape($name))="
foreach ($l in [IO.File]::ReadAllLines($ini)) {
    if ($l -match $skip) { continue }
    if ($l -match '^Commands=') {
        $cmds = @(($l -replace '^Commands=', '').Split(',') | Where-Object { $_ -and $_ -ne $name }) + $name
        $l = 'Commands=' + ($cmds -join ',')
    }
    $out.Add($l)
    if ($l -match '^Commands=') {
        $out.Add("Commandline.$name=$py")
        $out.Add("Argument.$name=`"$script`" `"{0}`"")
        $out.Add("RunInbackground.$name=True")
    }
}
[IO.File]::WriteAllLines($ini, $out, (New-Object Text.UTF8Encoding $true))
if ($es) { Write-Host "Comando '$name' añadido a Greenshot (copia del ini en $ini.bak)." }
else { Write-Host "Command '$name' added to Greenshot (ini backup at $ini.bak)." }
if ($gs) { Start-Process $gs }
