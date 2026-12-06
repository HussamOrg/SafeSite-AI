$projectRoot = $PSScriptRoot
$bundledNode = Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin'
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    if (-not (Test-Path (Join-Path $bundledNode 'node.exe'))) { throw 'Node.js could not be found.' }
    $env:PATH = "$bundledNode;$env:PATH"
}
$env:VIRTUAL_ENV = Join-Path $projectRoot '.venv'
$env:PATH = "$(Join-Path $projectRoot '.tools');$(Join-Path $env:VIRTUAL_ENV 'Scripts');$env:PATH"
$env:npm_config_cache = Join-Path $projectRoot '.tools\npm-cache'
$env:npm_config_prefix = Join-Path $projectRoot '.tools\npm-global'
$env:YOLO_CONFIG_DIR = Join-Path $projectRoot '.tools\ultralytics'
$env:YOLO_AUTOINSTALL = 'false'
$env:OMP_NUM_THREADS = '2'
$env:MKL_NUM_THREADS = '2'
Write-Host 'SafeSite development environment enabled for this PowerShell session.'
