# client/build_client.ps1
# เตรียม + คอมไพล์ไคลเอนต์ LastChaos G_THAI (Win32) บน GitHub Actions (windows-2022)
# ใช้หลัง clone ซอร์ส https://github.com/tx00100xt/LCSources-D3D9 (sparse: VSProjects/LC2018/Client) ไว้ที่ .\cs
#
#   pwsh -NoProfile -File client/build_client.ps1
#
param(
    [string]$ClientRoot = "cs/VSProjects/LC2018/Client",
    [string]$Configuration = "LCRelease",
    [string]$Platform = "Win32",
    [switch]$RegenerateEcc
)

$ErrorActionPreference = "Stop"
$repoRoot = (Get-Location).Path
$logDir = Join-Path $repoRoot "buildlogs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$script:logDir = $logDir
$script:sln = ""

function Write-Anno([string]$msg) {
    $m = ($msg -replace '%', '%25' -replace "`r", ' ' -replace "`n", ' ')
    if ($m.Length -gt 800) { $m = $m.Substring(0, 800) }
    Write-Output "::error::$m"
}

function Emit-Diagnostics {
    $files = Get-ChildItem $logDir -Filter *.log -ErrorAction SilentlyContinue
    $n = 0
    foreach ($f in $files) {
        if ($n -ge 8) { break }
        $hits = Get-Content $f -ErrorAction SilentlyContinue |
                Select-String -Pattern 'error|ERROR|ไม่สำเร็จ|Exception|fatal' |
                Select-Object -First 2
        foreach ($h in $hits) {
            if ($n -ge 8) { break }
            Write-Anno ("[" + $f.Name + "] " + $h.Line.Trim())
            $n++
        }
    }
}

function Show-Logged {
    # อ่านจาก pipeline (Tee-Object) แล้วเขียนออกจอ โดยไม่รั่วเข้า return value
    param([Parameter(ValueFromPipeline = $true)]$Line)
    process { Write-Host $Line }
}

function Invoke-MsBuild {
    param([string]$Targets, [string]$Toolset, [string]$Label)
    $msargs = @(
        $script:sln, "/m", "/nologo", "/v:m",
        "/p:Configuration=$Configuration",
        "/p:Platform=$Platform",
        "/p:PlatformToolset=$Toolset",
        "/p:WindowsTargetPlatformVersion=10.0",
        "/p:TreatWarningAsError=false"
    )
    if ($Targets) { $msargs += "/t:$Targets" }
    Write-Host "`n===== MSBuild $Label (toolset $Toolset) ====="
    & msbuild @msargs 2>&1 |
        Tee-Object -FilePath (Join-Path $logDir "$Label.log") | Show-Logged
    $rc = $LASTEXITCODE
    Write-Host "===== $Label exit = $rc"
    return $rc
}

function Invoke-Build {
    $clientRoot = (Resolve-Path $ClientRoot).Path
    $srcRoot = Join-Path $clientRoot "Sources.VS2019.DX9"
    $script:sln = Join-Path $srcRoot "LCClient.sln"
    $binDir = Join-Path $clientRoot "Bin"
    New-Item -ItemType Directory -Force $binDir | Out-Null
    Write-Host "== clientRoot: $clientRoot"
    Write-Host "== solution : $($script:sln)"

    # 1) G_USA -> G_THAI ใน 5 โปรเจกต์หลัก (+ เอา _AFXDLL ออกจาก Nksp)
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    foreach ($p in @("Engine", "EntitiesMP", "GameMP", "Nksp", "Shaders")) {
        $proj = Join-Path $srcRoot "$p\$p.vcxproj"
        if (-not (Test-Path $proj)) { throw "ไม่พบไฟล์ $proj" }
        $text = [System.IO.File]::ReadAllText($proj)
        $before = ([regex]::Matches($text, "G_USA")).Count
        $text = $text -replace "G_USA", "G_THAI"
        if ($p -eq "Nksp") { $text = $text -replace "_AFXDLL;", "" }
        [System.IO.File]::WriteAllText($proj, $text, $utf8NoBom)
        Write-Host ("   {0,-12} G_USA -> G_THAI : {1} จุด" -f $p, $before)
    }

    # 2) d3dx9.lib / d3dx9_43.dll จาก NuGet
    $dxLib = Join-Path $clientRoot "Tools.Win32\Libraries\DX9SDK\Lib\x86"
    New-Item -ItemType Directory -Force $dxLib | Out-Null
    New-Item -ItemType Directory -Force (Join-Path $clientRoot "Tools.Win32\Libraries\Client") | Out-Null
    if (-not (Test-Path (Join-Path $dxLib "d3dx9.lib"))) {
        $nuget = Join-Path $repoRoot "nuget.exe"
        if (-not (Test-Path $nuget)) {
            Invoke-WebRequest "https://dist.nuget.org/win-x86-commandline/latest/nuget.exe" -OutFile $nuget
        }
        $pkgDir = Join-Path $repoRoot "nugetpkgs"
        & $nuget install Microsoft.DXSDK.D3DX -Version 9.29.952.8 -OutputDirectory $pkgDir -NonInteractive 2>&1 |
            Tee-Object -FilePath (Join-Path $logDir "nuget.log") | Show-Logged
        if ($LASTEXITCODE -ne 0) { throw "nuget install Microsoft.DXSDK.D3DX ล้มเหลว" }
        $pkg = Get-ChildItem $pkgDir -Directory -Filter "Microsoft.DXSDK.D3DX*" | Select-Object -First 1
        if (-not $pkg) { throw "ไม่พบแพ็กเกจ Microsoft.DXSDK.D3DX หลังติดตั้ง" }
        Copy-Item (Join-Path $pkg.FullName "build\native\release\lib\x86\*") $dxLib -Force
        Copy-Item (Join-Path $pkg.FullName "build\native\release\bin\x86\*") $binDir -Force
    }
    Get-ChildItem $dxLib | ForEach-Object { Write-Host "   dx9 lib: $($_.Name) $($_.Length)" }

    # 3) คอมไพล์ ecc จาก ecc_fixed
    $eccDir = Join-Path $repoRoot "ecc_fixed"
    $eccOut = Join-Path $repoRoot "tools\ecc"
    New-Item -ItemType Directory -Force $eccOut | Out-Null

    if ($RegenerateEcc) {
        $env:PATH = "C:\ProgramData\chocolatey\bin;$env:PATH"
        if (-not (Get-Command win_bison -ErrorAction SilentlyContinue)) {
            choco install winflexbison3 -y --no-progress | Out-Null
            $env:PATH = "C:\ProgramData\chocolatey\bin;$env:PATH"
        }
        Push-Location $eccDir
        try {
            & win_bison -d -o Parser.cpp Parser.y 2>&1 |
                Tee-Object -FilePath (Join-Path $logDir "ecc-bison.log") | Show-Logged
            & win_flex -o Scanner.cpp Scanner.l 2>&1 |
                Tee-Object -FilePath (Join-Path $logDir "ecc-flex.log") | Show-Logged
        } finally { Pop-Location }
    }

    # Parser.cpp / Scanner.cpp อ้าง #include "Ecc/xxx.h" -> ทำ include root ที่มีโฟลเดอร์ Ecc
    $eccInc = Join-Path $repoRoot "eccinc"
    New-Item -ItemType Directory -Force (Join-Path $eccInc "Ecc") | Out-Null
    Copy-Item (Join-Path $eccDir "*.h") (Join-Path $eccInc "Ecc") -Force

    # คอมไพล์ในโฟลเดอร์ปลายทาง (ให้ cl วาง .obj ไว้ที่นั่นเอง เลี่ยงปัญหา /Fo กับหลายไฟล์)
    Push-Location $eccOut
    try {
        Write-Host "== คอมไพล์ ecc.exe"
        & cl /nologo /EHsc /O2 "/DYYMAXDEPTH=1000000" "/I$eccDir" "/I$eccInc" /Fe:ecc.exe `
            "$eccDir\Main.cpp" "$eccDir\Parser.cpp" "$eccDir\Scanner.cpp" 2>&1 |
            Tee-Object -FilePath (Join-Path $logDir "ecc-cl.log") | Show-Logged
        if ($LASTEXITCODE -ne 0) { throw "คอมไพล์ ecc.exe ไม่สำเร็จ (exit $LASTEXITCODE)" }
    } finally { Pop-Location }

    $eccExe = Join-Path $eccOut "ecc.exe"
    if (-not (Test-Path $eccExe)) { throw "ไม่พบ ecc.exe" }
    Write-Host "== ecc.exe: $((Get-Item $eccExe).Length) ไบต์"
    $env:PATH = "$eccOut;$env:PATH"
    $env:PATH | Out-File -FilePath $env:GITHUB_PATH -Append

    # 4) build: ไลบรารีก่อน แล้วค่อย 5 โปรเจกต์หลัก
    $libTargets = "lua;tinyxml;OpenAES;zlib;libPng;libogg;libvorbis;libvorbisfile;LCCrypt;SharedMemory"
    $mainTargets = "Engine;EntitiesMP;GameMP;Shaders;Nksp"

    $built = $false
    foreach ($toolset in @("v142", "v143")) {
        Write-Host "`n########## ลอง toolset $toolset ##########"
        $rc1 = Invoke-MsBuild -Targets $libTargets -Toolset $toolset -Label "libs-$toolset"
        if ($rc1 -ne 0) { Write-Warning "build ไลบรารีพื้นฐานไม่ผ่านด้วย $toolset"; continue }
        $rc2 = Invoke-MsBuild -Targets $mainTargets -Toolset $toolset -Label "main-$toolset"
        if ($rc2 -eq 0) { $built = $true; break }
    }

    Write-Host "`n== ไฟล์ใน Bin =="
    Get-ChildItem $binDir -File | Sort-Object Name | ForEach-Object {
        Write-Host ("   {0,-28} {1,12}" -f $_.Name, $_.Length)
    }

    $wanted = @("Nksp.exe", "Engine.dll", "EntitiesMP.dll", "GameMP.dll", "Shaders.dll",
                "ogg.dll", "vorbis.dll", "vorbisfile.dll", "d3dx9_43.dll")
    $missing = @($wanted | Where-Object { -not (Test-Path (Join-Path $binDir $_)) })
    if ($missing.Count -gt 0) {
        throw ("ขาดไฟล์: " + ($missing -join ', '))
    }
    Write-Host "`nสร้างครบทุกไฟล์ที่ต้องการ"
    return $built
}

try {
    $ok = Invoke-Build
    if (-not $ok) { throw "msbuild ไม่ผ่านทุก toolset" }
    exit 0
} catch {
    Write-Host "`n!!! ล้มเหลว: $($_.Exception.Message)"
    Write-Anno ("ล้มเหลว: " + $_.Exception.Message)
    Emit-Diagnostics
    exit 1
}
