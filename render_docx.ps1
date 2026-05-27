param(
    [Parameter(Mandatory = $true)]
    [string]$Docx,

    [string]$OutputDir = ""
)

$ErrorActionPreference = "Stop"

$LibreOfficeBin = "C:\Program Files\LibreOffice\program"
$PopplerBin = "C:\Users\shan\AppData\Local\Microsoft\WinGet\Packages\oschwartz10612.Poppler_Microsoft.Winget.Source_8wekyb3d8bbwe\poppler-25.07.0\Library\bin"
$PythonExe = "C:\Users\shan\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
$Renderer = "C:\Users\shan\.codex\plugins\cache\openai-primary-runtime\documents\26.513.11550\skills\documents\render_docx.py"

if (-not (Test-Path -LiteralPath $Docx)) {
    throw "DOCX not found: $Docx"
}

foreach ($path in @($LibreOfficeBin, $PopplerBin)) {
    if (Test-Path -LiteralPath $path) {
        $env:Path = "$path;$env:Path"
    }
}

$docPath = (Resolve-Path -LiteralPath $Docx).Path

if ([string]::IsNullOrWhiteSpace($OutputDir)) {
    $parent = Split-Path -Parent $docPath
    $stem = [IO.Path]::GetFileNameWithoutExtension($docPath)
    $OutputDir = Join-Path $parent ($stem + "_rendered")
}

New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

& $PythonExe $Renderer $docPath --output_dir $OutputDir --emit_pdf --verbose

Write-Host "Rendered files:"
Get-ChildItem -LiteralPath $OutputDir | Sort-Object Name | Select-Object Name, Length
