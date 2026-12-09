# client/build_client.ps1
# สคริปต์เตรียม + คอมไพล์ไคลเอนต์ LastChaos G_THAI (Win32) บน GitHub Actions (windows-2022)
#
# ใช้หลัง clone ซอร์ส https://github.com/tx00100xt/LCSources-D3D9 (sparse: VSProjects/LC2018/Client) ไว้ที่ .\cs
#
#   pwsh -File client/build_client.ps1
#
param(
    [string]$ClientRoot = "cs/VSProjects/LC2018/Client",
    [string]$Configuration = "LCRelease",
    [string]$Platform = "Win32"
)

$ErrorActionPreference = "Stop"
$repoRoot = (Get-Location).Path
$logDir = Join-Path $repoRoot "buildlogs"
New-Item -ItemType Directory -Force $logDir | Out-Null

$clientRoot = (Resolve-Path $ClientRoot).Path
$srcRoot = Join-Path $clientRoot "Sources.VS2019.DX9"
$sln = Join-Path $srcRoot "LCClient.sln"
$binDir = Join-Path $clientRoot "Bin"
New-Item -ItemType Directory -Force $binDir | Out-Null

Write-Host "== clientRoot: $clientRoot"
Write-Host "== solution : $sln"

# ---------------------------------------------------------------------------
# 1) เปลี่ยน G_USA -> G_THAI ใน 5 โปรเจกต์หลัก
# ---------------------------------------------------------------------------
$thaiProjects = @("Engine", "EntitiesMP", "GameMP", "Nksp", "Shaders")
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
foreach ($p in $thaiProjects) {
    $proj = Join-Path $srcRoot "$p\$p.vcxproj"
    if (-not (Test-Path $proj)) { throw "ไม่พบไฟล์ $proj" }
    $text = [System.IO.File]::ReadAllText($proj)
    $before = ([regex]::Matches($text, "G_USA")).Count
    $text = $text -replace "G_USA", "G_THAI"
    if ($p -eq "Nksp") {
        # เอา _AFXDLL ออก (ปัญหา MFC ตอน build ด้วย toolset ใหม่)
        $text = $text -replace "_AFXDLL;", ""
    }
    [System.IO.File]::WriteAllText($proj, $text, $utf8NoBom)
    Write-Host ("   {0,-12} G_USA -> G_THAI : {1} จุด" -f $p, $before)
}

# ---------------------------------------------------------------------------
# 2) d3dx9.lib / d3dx9_43.dll จาก NuGet Microsoft.DXSDK.D3DX
# ---------------------------------------------------------------------------
$dxLib = Join-Path $clientRoot "Tools.Win32\Libraries\DX9SDK\Lib\x86"
New-Item -ItemType Directory -Force $dxLib | Out-Null
New-Item -ItemType Directory -Force (Join-Path $clientRoot "Tools.Win32\Libraries\Client") | Out-Null
if (-not (Test-Path (Join-Path $dxLib "d3dx9.lib"))) {
    $nuget = Join-Path $repoRoot "nuget.exe"
    if (-not (Test-Path $nuget)) {
        Invoke-WebRequest "https://dist.nuget.org/win-x86-commandline/latest/nuget.exe" -OutFile $nuget
    }
    $pkgDir = Join-Path $repoRoot "nugetpkgs"
    & $nuget install Microsoft.DXSDK.D3DX -Version 9.29.952.8 -OutputDirectory $pkgDir -NonInteractive
    $pkg = Get-ChildItem $pkgDir -Directory -Filter "Microsoft.DXSDK.D3DX*" | Select-Object -First 1
    if (-not $pkg) { throw "ติดตั้งแพ็กเกจ Microsoft.DXSDK.D3DX ไม่สำเร็จ" }
    Copy-Item (Join-Path $pkg.FullName "build\native\release\lib\x86\*") $dxLib -Force
    Copy-Item (Join-Path $pkg.FullName "build\native\release\bin\x86\*") $binDir -Force
}
Get-ChildItem $dxLib | ForEach-Object { Write-Host "   dx9 lib: $($_.Name) $($_.Length)" }

# ---------------------------------------------------------------------------
# 3) คอมไพล์ ecc (ตัวแปลง .es -> .cpp) จาก ecc_fixed
# ---------------------------------------------------------------------------
$eccDir = Join-Path $repoRoot "ecc_fixed"
$eccOut = Join-Path $repoRoot "tools\ecc"
New-Item -ItemType Directory -Force $eccOut | Out-Null

$bison = (Get-Command win_bison -ErrorAction SilentlyContinue)
$flex = (Get-Command win_flex -ErrorAction SilentlyContinue)
if (-not $bison -or -not $flex) {
    Write-Host "== ติดตั้ง winflexbison3"
    choco install winflexbison3 -y --no-progress | Out-Null
    $env:PATH = "C:\ProgramData\chocolatey\bin;$env:PATH"
    $bison = (Get-Command win_bison -ErrorAction SilentlyContinue)
    $flex = (Get-Command win_flex -ErrorAction SilentlyContinue)
}

Push-Location $eccDir
try {
    if ($bison -and $flex) {
        Write-Host "== สร้าง Parser.cpp / Scanner.cpp ใหม่จาก Parser.y / Scanner.l (ฉบับแก้แล้ว)"
        & win_bison -d -o Parser.cpp Parser.y 2>&1 | Tee-Object -FilePath (Join-Path $logDir "ecc-bison.log")
        if ($LASTEXITCODE -ne 0) { Write-Warning "bison ล้มเหลว — ใช้ Parser.cpp ที่แนบมา" }
        & win_flex -o Scanner.cpp Scanner.l 2>&1 | Tee-Object -FilePath (Join-Path $logDir "ecc-flex.log")
        if ($LASTEXITCODE -ne 0) { Write-Warning "flex ล้มเหลว — ใช้ Scanner.cpp ที่แนบมา" }
    } else {
        Write-Warning "ไม่พบ win_bison/win_flex — ใช้ Parser.cpp / Scanner.cpp ที่แนบมา"
    }

    Write-Host "== คอมไพล์ ecc.exe"
    & cl /nologo /EHsc /O2 /DYYMAXDEPTH=1000000 /I. `
        /Fe:"$eccOut\ecc.exe" /Fo:"$eccOut\\" `
        Main.cpp Parser.cpp Scanner.cpp 2>&1 | Tee-Object -FilePath (Join-Path $logDir "ecc-cl.log")
    if ($LASTEXITCODE -ne 0) { throw "คอมไพล์ ecc.exe ไม่สำเร็จ (exit $LASTEXITCODE)" }
} finally {
    Pop-Location
}
Write-Host "== ecc.exe: $((Get-Item (Join-Path $eccOut 'ecc.exe')).Length) ไบต์"
$env:PATH = "$eccOut;$env:PATH"
$env:PATH | Out-File -FilePath $env:GITHUB_PATH -Append

# ทดสอบ ecc กับไฟล์ .es หนึ่งไฟล์
Push-Location (Join-Path $srcRoot "EntitiesMP")
try {
    Copy-Item "Character.es" "..\..\..\ecc-smoke.es" -Force
    & ecc "Character.es" 2>&1 | Tee-Object -FilePath (Join-Path $logDir "ecc-smoke.log")
    if (Test-Path "Character.cpp") { Write-Host "== ecc ทดสอบผ่าน (ได้ Character.cpp)" }
    else { Write-Warning "ecc ทดสอบไม่สร้าง Character.cpp" }
} finally { Pop-Location }

# ---------------------------------------------------------------------------
# 4) build ด้วย MSBuild
# ---------------------------------------------------------------------------
$libTargets = "lua;tinyxml;OpenAES;zlib;libPng;libogg;libvorbis;libvorbisfile;LCCrypt;SharedMemory"
$mainTargets = "Engine;EntitiesMP;GameMP;Shaders;Nksp"

function Invoke-MsBuild {
    param([string]$Targets, [string]$Toolset, [string]$Label)
    $msargs = @(
        $sln, "/m", "/nologo", "/v:m",
        "/p:Configuration=$Configuration",
        "/p:Platform=$Platform",
        "/p:PlatformToolset=$Toolset",
        "/p:WindowsTargetPlatformVersion=10.0",
        "/p:TreatWarningAsError=false",
        "/p:TrackFileAccess=false"
    )
    if ($Targets) { $msargs += "/t:$Targets" }
    Write-Host "`n===== MSBuild $Label (toolset $Toolset) ====="
    & msbuild @msargs 2>&1 | Tee-Object -FilePath (Join-Path $logDir "$Label.log")
    Write-Host "===== $Label exit = $LASTEXITCODE"
    return $LASTEXITCODE
}

$ok = $false
foreach ($toolset in @("v142", "v143")) {
    Write-Host "`n########## ลอง toolset $toolset ##########"
    $rc1 = Invoke-MsBuild -Targets $libTargets -Toolset $toolset -Label "libs-$toolset"
    if ($rc1 -ne 0) {
        Write-Warning "build ไลบรารีพื้นฐานไม่ผ่านด้วย $toolset"
        continue
    }
    $rc2 = Invoke-MsBuild -Targets $mainTargets -Toolset $toolset -Label "main-$toolset"
    if ($rc2 -eq 0) { $ok = $true; break }
}

Write-Host "`n== ไฟล์ใน Bin =="
Get-ChildItem $binDir -File | Sort-Object Name | ForEach-Object {
    Write-Host ("   {0,-28} {1,12}" -f $_.Name, $_.Length)
}

$wanted = @("Nksp.exe", "Engine.dll", "EntitiesMP.dll", "GameMP.dll", "Shaders.dll",
            "ogg.dll", "vorbis.dll", "vorbisfile.dll", "d3dx9_43.dll")
$missing = @()
foreach ($f in $wanted) {
    if (-not (Test-Path (Join-Path $binDir $f))) { $missing += $f }
}
if ($missing.Count -gt 0) {
    Write-Host "`nขาดไฟล์: $($missing -join ', ')"
    exit 1
}
Write-Host "`nสร้างครบทุกไฟล์ที่ต้องการ"
if (-not $ok) { exit 1 }
exit 0
