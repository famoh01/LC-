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
$script:preferredToolset = ""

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

    # 1.5) ใส่แพตช์แก้คอมไพล์ของซอร์สอัปสตรีม (G_THAI)
    $patchDir = Join-Path $repoRoot "client\patches"
    if (Test-Path $patchDir) {
        foreach ($pf in (Get-ChildItem $patchDir -Filter *.patch | Sort-Object Name)) {
            Write-Host "== git apply $($pf.Name)"
            & git -C (Join-Path $repoRoot "cs") apply --whitespace=nowarn $pf.FullName 2>&1 |
                Tee-Object -FilePath (Join-Path $logDir ("patch-" + $pf.BaseName + ".log")) | Show-Logged
            if ($LASTEXITCODE -ne 0) { throw "ใส่แพตช์ $($pf.Name) ไม่สำเร็จ" }
        }
    }

    # 1.8) Boost 1.78 (v142 / x32) สำหรับ MSVC auto-link (boost/thread.hpp, asio)
    $boostCache = Join-Path $repoRoot "boost-cache"
    New-Item -ItemType Directory -Force $boostCache | Out-Null
    $libDir = Join-Path $clientRoot "Tools.Win32\Libraries\Client"
    $needBoost = "libboost_thread-mt-x32-1_78.lib"   # ตรวจแบบไม่ระบุรุ่น vc14x
    if (-not (Test-Path (Join-Path $boostCache $needBoost))) {
        $tmp = Join-Path $env:RUNNER_TEMP "boost1478"
        New-Item -ItemType Directory -Force $tmp | Out-Null
        $ok = $false

        # 1.8.1 ลองใช้ไบนารีสำเร็จรูป (msvc-14.2, 32-bit) จาก SourceForge
        try {
            $exe = Join-Path $env:RUNNER_TEMP "boost_1_78_0-msvc-14.2-32.exe"
            Write-Host "== ดาวน์โหลด Boost 1.78 binaries (msvc-14.2 x32)"
            Invoke-WebRequest -Uri "https://sourceforge.net/projects/boost/files/boost-binaries/1.78.0/boost_1_78_0-msvc-14.2-32.exe/download" `
                -OutFile $exe -MaximumRetryCount 2 -RetryIntervalSec 10
            $size = (Get-Item $exe).Length
            Write-Host "   ได้ไฟล์ $size ไบต์"
            if ($size -gt 20MB) {
                7z x $exe "-o$tmp\bin" -y | Out-Null
                $found = @(Get-ChildItem (Join-Path $tmp "bin") -Recurse -Filter "libboost_*-vc142-mt-x32-1_78.lib")
                Write-Host "   พบไลบรารี $($found.Count) ไฟล์"
                if ($found.Count -gt 0) {
                    $found | ForEach-Object { Copy-Item $_.FullName $boostCache -Force }
                    $ok = $true
                }
            }
        } catch {
            Write-Host "   ใช้ไบนารีสำเร็จรูปไม่ได้: $($_.Exception.Message)"
        }

        # 1.8.2 fallback: build จากซอร์สด้วย b2 (ในสภาพแวดล้อม vcvarsall x86)
        if (-not $ok) {
            Write-Host "== fallback: build Boost 1.78 จากซอร์ส (b2, x86, static, /MD)"
            $zip = Join-Path $env:RUNNER_TEMP "boost_1_78_0.7z"
            Invoke-WebRequest -Uri "https://archives.boost.io/release/1.78.0/source/boost_1_78_0.7z" -OutFile $zip
            Write-Host "   ดาวน์โหลดซอร์ส $((Get-Item $zip).Length) ไบต์"
            7z x $zip "-o$tmp\src" -y | Out-Null
            $src = Join-Path $tmp "src\boost_1_78_0"
            if (-not (Test-Path $src)) { throw "แตกไฟล์ซอร์ส Boost ไม่สำเร็จ" }

            $vswhere = Join-Path ${env:ProgramFiles(x86)} "Microsoft Visual Studio\Installer\vswhere.exe"
            $vsPath = & $vswhere -latest -products * -property installationPath
            $vcvars = Join-Path $vsPath "VC\Auxiliary\Build\vcvarsall.bat"
            Write-Host "   vcvars: $vcvars (exists=$(Test-Path $vcvars))"

            $bat = Join-Path $env:RUNNER_TEMP "build_boost.bat"
            $lines = @(
                "@echo off",
                "call `"$vcvars`" x86",
                "cd /d `"$src`"",
                "call bootstrap.bat",
                "b2.exe -j4 --with-thread --with-system --with-chrono --with-date_time link=static runtime-link=shared threading=multi address-model=32 toolset=msvc stage",
                "exit /b %ERRORLEVEL%"
            )
            Set-Content -Path $bat -Value $lines -Encoding ASCII
            & cmd /c $bat 2>&1 | Tee-Object -FilePath (Join-Path $logDir "boost-build.log") | Show-Logged

            $built = @(Get-ChildItem (Join-Path $src "stage\lib") -Filter "libboost_*-mt-x32-1_78.lib" -ErrorAction SilentlyContinue)
            Write-Host "   build ได้ $($built.Count) ไฟล์"
            $built | ForEach-Object { Copy-Item $_.FullName $boostCache -Force }
        }
    }
    Get-ChildItem $boostCache -Filter "libboost_*-mt-x32-1_78.lib" -ErrorAction SilentlyContinue |
        ForEach-Object { Copy-Item $_.FullName $libDir -Force }
    $threadLib = Get-ChildItem $libDir -Filter "libboost_thread-vc14?-mt-x32-1_78.lib" -ErrorAction SilentlyContinue |
                 Select-Object -First 1
    if (-not $threadLib) {
        Get-Content (Join-Path $logDir "boost-build.log") -ErrorAction SilentlyContinue |
            Select-String -Pattern 'error:|failed|exception' | Select-Object -First 6 |
            ForEach-Object { Write-Anno ("[boost] " + $_.Line.Trim()) }
        throw "ไม่พบ libboost_thread (Boost 1.78 x32) — ดู buildlogs/boost-build.log"
    }
    if ($threadLib.Name -match "vc(\d{3})") { $script:preferredToolset = "v" + $Matches[1] }
    Write-Host "== Boost 1.78 พร้อมใช้งาน (toolset ที่ตรงกัน: $($script:preferredToolset))"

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

    # 3) คอมไพล์ ecc (ตัวแปลง .es -> .cpp) จาก ecc_fixed
    $eccDir = Join-Path $repoRoot "ecc_fixed"
    $eccOut = Join-Path $repoRoot "tools\ecc"
    $eccWork = Join-Path $repoRoot "eccwork"
    New-Item -ItemType Directory -Force $eccOut | Out-Null
    if (Test-Path $eccWork) { Remove-Item $eccWork -Recurse -Force }
    New-Item -ItemType Directory -Force $eccWork | Out-Null
    Copy-Item (Join-Path $eccDir "*") $eccWork -Recurse -Force

    # 3.1) สร้าง Parser.cpp / Scanner.cpp ใหม่ด้วย winflexbison3 (ถ้าติดตั้งได้)
    $env:PATH = "C:\ProgramData\chocolatey\bin;$env:PATH"
    if (-not (Get-Command win_bison -ErrorAction SilentlyContinue)) {
        Write-Host "== ติดตั้ง winflexbison3"
        choco install winflexbison3 -y --no-progress 2>&1 |
            Tee-Object -FilePath (Join-Path $logDir "choco.log") | Show-Logged
        $env:PATH = "C:\ProgramData\chocolatey\bin;$env:PATH"
    }
    Push-Location $eccWork
    try {
        if ((Get-Command win_bison -ErrorAction SilentlyContinue) -and (Get-Command win_flex -ErrorAction SilentlyContinue)) {
            Write-Host "== win_bison / win_flex: สร้าง Parser.cpp + Scanner.cpp ใหม่"
            & win_bison -d -o Parser.cpp Parser.y 2>&1 |
                Tee-Object -FilePath (Join-Path $logDir "ecc-bison.log") | Show-Logged
            if (Test-Path "Parser.hpp") { Move-Item "Parser.hpp" "Parser.h" -Force }
            & win_flex -o Scanner.cpp Scanner.l 2>&1 |
                Tee-Object -FilePath (Join-Path $logDir "ecc-flex.log") | Show-Logged
        } else {
            Write-Warning "ไม่พบ win_bison/win_flex — ใช้ Parser.cpp / Scanner.cpp ที่แนบมา"
        }
    } finally { Pop-Location }

    # 3.2) แก้ความต่างของไฟล์ที่ generate บน Windows/Linux
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    $parserCpp = Join-Path $eccWork "Parser.cpp"
    $t = [System.IO.File]::ReadAllText($parserCpp)
    $t = $t -replace "Parser\.hpp", "Parser.h"
    [System.IO.File]::WriteAllText($parserCpp, $t, $utf8)

    $scannerCpp = Join-Path $eccWork "Scanner.cpp"
    $t = [System.IO.File]::ReadAllText($scannerCpp)
    $t = $t -replace "#include <unistd\.h>\s*\r?\n", "#include <io.h>`r`n"
    [System.IO.File]::WriteAllText($scannerCpp, $t, $utf8)

    # 3.3) include root ให้ #include "Ecc/xxx.h" ทำงาน
    $eccInc = Join-Path $repoRoot "eccinc"
    if (Test-Path $eccInc) { Remove-Item $eccInc -Recurse -Force }
    New-Item -ItemType Directory -Force (Join-Path $eccInc "Ecc") | Out-Null
    Copy-Item (Join-Path $eccWork "*.h") (Join-Path $eccInc "Ecc") -Force

    # 3.4) คอมไพล์ในโฟลเดอร์ปลายทาง (cl วาง .obj ที่นั่นเอง เลี่ยงปัญหา /Fo กับหลายไฟล์)
    Push-Location $eccOut
    try {
        Write-Host "== คอมไพล์ ecc.exe"
        & cl /nologo /EHsc /O2 "/DYYMAXDEPTH=1000000" "/I$eccWork" "/I$eccInc" /Fe:ecc.exe `
            "$eccWork\Main.cpp" "$eccWork\Parser.cpp" "$eccWork\Scanner.cpp" 2>&1 |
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
    $toolset = $script:preferredToolset
    if (-not $toolset) { $toolset = "v142" }
    Write-Host "== ใช้ toolset $toolset (ให้ตรงกับ Boost ที่เตรียมไว้)"
    $rc1 = Invoke-MsBuild -Targets $libTargets -Toolset $toolset -Label "libs-$toolset"
    if ($rc1 -ne 0) { throw "build ไลบรารีพื้นฐานไม่ผ่าน (toolset $toolset)" }
    $rc2 = Invoke-MsBuild -Targets $mainTargets -Toolset $toolset -Label "main-$toolset"
    if ($rc2 -eq 0) {
        $built = $true
    } else {
        # ถ้าล้มเหลวเพราะ "ไม่มี toolset v142" เท่านั้น จึงลอง v143
        $mainLog = Get-Content (Join-Path $logDir "main-$toolset.log") -Raw -ErrorAction SilentlyContinue
        if ($mainLog -and ($mainLog -match 'MSB8020|MSB8036|platform toolset[^\r\n]*not')) {
            if ($toolset -eq "v143") { $toolset = "v142" } else { $toolset = "v143" }
            Write-Warning "ไม่พบ toolset เดิม — ลองใหม่ด้วย $toolset"
            $rc1 = Invoke-MsBuild -Targets $libTargets -Toolset $toolset -Label "libs-$toolset"
            if ($rc1 -ne 0) { throw "build ไลบรารีพื้นฐานไม่ผ่าน (toolset $toolset)" }
            $rc2 = Invoke-MsBuild -Targets $mainTargets -Toolset $toolset -Label "main-$toolset"
            if ($rc2 -eq 0) { $built = $true }
        }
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
