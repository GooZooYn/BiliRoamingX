#requires -Version 7.0
<#
.SYNOPSIS
  Reproducible local build for the standalone BiliUnlock LSPosed module.
.DESCRIPTION
  Uses only the module sources plus Android build-tools/platform. Xposed API stubs are
  compile-only and are explicitly excluded from classes.dex. Signing credentials are
  read from environment variables or supplied as SecureString/string parameters.
#>
param(
    [string]$ProjectRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$AndroidJar = "D:\Tools\Android\platforms\android-35\android.jar",
    [string]$PythonExe = "D:\Tools\python\python.exe",
    [string]$BuildToolsDir = "D:\Tools\Android\build-tools\35.0.0",
    [string]$KeystorePath = "",
    [string]$KeyAlias = "localtest",
    [string]$KeystorePass = $env:BILIUNLOCK_KS_PASS,
    [string]$KeyPass = $env:BILIUNLOCK_KEY_PASS,
    [switch]$SkipSign
)
$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
$ModuleDir = Join-Path $ProjectRoot "lsp-module"
$BuildDir = Join-Path $ProjectRoot "work\lsposed\build"
$DistDir = Join-Path $ProjectRoot "dist"
$OutputApk = Join-Path $DistDir "BiliUnlock-LSPosed-1.0.0.apk"
$Jar = $AndroidJar
if (-not (Test-Path -LiteralPath $Jar)) { throw "Android platform jar not found: $Jar" }
if (-not (Test-Path -LiteralPath (Join-Path $BuildToolsDir "d8.bat"))) { throw "Android build-tools not found: $BuildToolsDir" }
New-Item -ItemType Directory -Force -Path $BuildDir, $DistDir | Out-Null
$Generated = @("classes", "gen", "dex")
foreach ($dir in $Generated) {
    $path = Join-Path $BuildDir $dir
    if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $path | Out-Null
}
$ResZip = Join-Path $BuildDir "res.zip"
$Unsigned = Join-Path $BuildDir "module-unsigned.apk"
$Raw = Join-Path $BuildDir "module-raw.apk"
$Aligned = Join-Path $BuildDir "module-aligned.apk"
$Dex = Join-Path $BuildDir "dex\classes.dex"
$Classes = Join-Path $BuildDir "classes"
$Gen = Join-Path $BuildDir "gen"
& (Join-Path $BuildToolsDir "aapt2.exe") compile --dir (Join-Path $ModuleDir "res") -o $ResZip
if ($LASTEXITCODE -ne 0) { throw "aapt2 compile failed: $LASTEXITCODE" }
& (Join-Path $BuildToolsDir "aapt2.exe") link -o $Unsigned -I $Jar `
    --manifest (Join-Path $ModuleDir "AndroidManifest.xml") -R $ResZip `
    -A (Join-Path $ModuleDir "assets") --java $Gen --auto-add-overlay `
    --min-sdk-version 24 --target-sdk-version 35
if ($LASTEXITCODE -ne 0) { throw "aapt2 link failed: $LASTEXITCODE" }
$Sources = @()
$Sources += Get-ChildItem -LiteralPath (Join-Path $ModuleDir "stubs"), (Join-Path $ModuleDir "src"), $Gen -Recurse -Filter "*.java" | ForEach-Object FullName
& javac -nowarn -Xlint:-options -source 8 -target 8 -encoding UTF-8 -classpath $Jar -d $Classes @Sources
if ($LASTEXITCODE -ne 0) { throw "javac failed: $LASTEXITCODE" }
# Compile-time Xposed stubs must never be packaged: LSPosed rejects modules that bundle its API.
$ModuleClasses = Get-ChildItem -LiteralPath $Classes -Recurse -Filter "*.class" | Where-Object { $_.FullName -notmatch "\\de\\robv\\android\\xposed\\" } | ForEach-Object FullName
if (-not $ModuleClasses) { throw "No module classes were compiled" }
& (Join-Path $BuildToolsDir "d8.bat") --release --lib $Jar --min-api 24 --output (Join-Path $BuildDir "dex") @ModuleClasses
if ($LASTEXITCODE -ne 0) { throw "d8 failed: $LASTEXITCODE" }
& $PythonExe (Join-Path $ModuleDir "tools\pack_dex.py") $Unsigned $Dex $Raw
if ($LASTEXITCODE -ne 0) { throw "DEX packaging failed: $LASTEXITCODE" }
& (Join-Path $BuildToolsDir "zipalign.exe") -f -p 4 $Raw $Aligned
if ($LASTEXITCODE -ne 0) { throw "zipalign failed: $LASTEXITCODE" }
if ($SkipSign) { Write-Output "Unsigned aligned APK: $Aligned"; exit 0 }
if (-not $KeystorePath) { $KeystorePath = Join-Path $ProjectRoot "work\signing\local-test.keystore" }
if (-not $KeystorePass) { throw "KeystorePass is empty; set BILIUNLOCK_KS_PASS or pass -KeystorePass" }
if (-not $KeyPass) { $KeyPass = $KeystorePass }
$AndroidHome = Split-Path -Parent (Split-Path -Parent $BuildToolsDir)
$env:JAVA_HOME = if ($env:JAVA_HOME) { $env:JAVA_HOME } else { "D:\Tools\Android\jbr" }
& (Join-Path $BuildToolsDir "apksigner.bat") sign --ks $KeystorePath --ks-key-alias $KeyAlias `
    --ks-pass "pass:$KeystorePass" --key-pass "pass:$KeyPass" `
    --v1-signing-enabled false --v2-signing-enabled true --v3-signing-enabled true `
    --out $OutputApk $Aligned
if ($LASTEXITCODE -ne 0) { throw "apksigner failed: $LASTEXITCODE" }
& (Join-Path $BuildToolsDir "apksigner.bat") verify --verbose --print-certs $OutputApk
if ($LASTEXITCODE -ne 0) { throw "apksigner verify failed: $LASTEXITCODE" }
& (Join-Path $BuildToolsDir "zipalign.exe") -c -p 4 $OutputApk
if ($LASTEXITCODE -ne 0) { throw "zipalign verification failed: $LASTEXITCODE" }
$Hash = (Get-FileHash -LiteralPath $OutputApk -Algorithm SHA256).Hash
Write-Output "APK: $OutputApk"
Write-Output "SHA256: $Hash"
Write-Output "Size: $((Get-Item -LiteralPath $OutputApk).Length)"