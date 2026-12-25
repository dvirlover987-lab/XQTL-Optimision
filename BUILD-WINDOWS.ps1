$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

Write-Host 'XQTL Optimision - Windows release build' -ForegroundColor Magenta
Write-Host '1/4 Running automated safety tests...'
py -3 -m unittest -v test_xqtl.py
if ($LASTEXITCODE -ne 0) { throw "Tests failed with exit code $LASTEXITCODE. Build stopped." }

Write-Host '2/4 Checking Python syntax...'
py -3 -m py_compile main.py test_xqtl.py
if ($LASTEXITCODE -ne 0) { throw "Syntax check failed. Build stopped." }

Write-Host '3/4 Installing build dependencies...'
py -3 -m pip install --upgrade pyinstaller pillow
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }

Write-Host '4/4 Building the standalone Windows app...'
py -3 -m PyInstaller --noconfirm --clean --windowed --onefile `
  --name 'XQTL-Optimision' `
  --icon 'assets\xqtl.ico' `
  --add-data 'assets\xqtl_bear.png;assets' `
  --collect-all PIL `
  main.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed with exit code $LASTEXITCODE" }

$exe = Join-Path $PSScriptRoot 'dist\XQTL-Optimision.exe'
if (!(Test-Path $exe)) { throw "Build reported success but EXE was not found: $exe" }
Write-Host "Build complete: $exe" -ForegroundColor Green
Write-Host 'Launch normally as a standard user. Only use elevation for the Windows restore-point feature.'
