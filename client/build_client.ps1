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

function Test-PeBinary([string]$path) {
    # ตรวจว่าเป็น PE 32-bit จริง (MZ + PE\0\0 + IMAGE_FILE_MACHINE_I386)
    # กันกรณีไฟล์ถูกสร้างแต่เขียนไม่เสร็จ / ไฟล์ 0 ไบต์
    try {
        if (-not (Test-Path -LiteralPath $path)) { return $false }
        $b = [System.IO.File]::ReadAllBytes($path)
        if ($b.Length -lt 64) { return $false }
        if ($b[0] -ne 0x4D -or $b[1] -ne 0x5A) { return $false }
        $peOff = [BitConverter]::ToInt32($b, 0x3C)
        if ($peOff -lt 0 -or ($peOff + 6) -gt $b.Length) { return $false }
        if ($b[$peOff] -ne 0x50 -or $b[$peOff + 1] -ne 0x45 -or
            $b[$peOff + 2] -ne 0x00 -or $b[$peOff + 3] -ne 0x00) { return $false }
        $machine = [BitConverter]::ToUInt16($b, $peOff + 4)
        return ($machine -eq 0x014C)
    } catch { return $false }
}

function Emit-AudioLogDetail {
    # รวมท้าย log ของ 3 โปรเจกต์เสียง + log cl ไว้ใน annotation เดียว
    # (เพดาน annotation ของ check-run มีจำกัด จึงไม่เดินทีละบรรทัด)
    $pats = @("libs-libogg_dynamic-*.log", "libs-libvorbis_dynamic-*.log",
              "libs-libvorbisfile_dynamic-*.log", "ogg-cl.log", "vorbis-cl.log", "vorbisfile-cl.log")
    $parts = @()
    foreach ($pat in $pats) {
        $f = Get-ChildItem $logDir -Filter $pat -File -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $f) { continue }
        $t = Get-Content $f.FullName -Raw -ErrorAction SilentlyContinue
        if (-not $t) { continue }
        if ($t.Length -gt 1200) { $t = $t.Substring($t.Length - 1200) }
        $t = ($t -replace "`r", " " -replace "`n", " | ").Trim()
        $parts += ("[" + $f.Name + "] " + $t)
    }
    if ($parts.Count -gt 0) {
        $m = (($parts -join "  ||  ") -replace '%', '%25')
        if ($m.Length -gt 8000) { $m = $m.Substring(0, 8000) }
        Write-Output "::error::$m"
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

    # 1.5) แก้จุดที่ซอร์สอัปสตรีมคอมไพล์ไม่ผ่าน (แก้ระดับ byte, รันซ้ำได้)
    $fixScript = Join-Path $repoRoot "client\fix_gthai_sources.py"
    $py = (Get-Command python -ErrorAction SilentlyContinue)
    if (-not $py) { $py = (Get-Command py -ErrorAction SilentlyContinue) }
    if (-not $py) { throw "ไม่พบ python สำหรับรัน fix_gthai_sources.py" }
    $env:PYTHONIOENCODING = "utf-8"
    Write-Host "== แก้ซอร์ส G_THAI ด้วย $($py.Source)"
    & $py.Source $fixScript (Join-Path $repoRoot "cs") 2>&1 |
        Tee-Object -FilePath (Join-Path $logDir "fix-gthai.log") | Show-Logged
    if ($LASTEXITCODE -ne 0) { throw "แก้ซอร์ส G_THAI ไม่สำเร็จ (exit $LASTEXITCODE)" }

    # 1.8) Boost 1.78 (x86, static, /MD) ให้ตรงกับ MSVC auto-link ของโปรเจกต์
    $boostCache = Join-Path $repoRoot "boost-cache"
    $libDir = Join-Path $clientRoot "Tools.Win32\Libraries\Client"
    $wantedBoost = @("thread", "system", "chrono", "date_time")

    $haveAll = $true
    foreach ($b in $wantedBoost) {
        if (-not (Get-ChildItem $boostCache -Filter "libboost_$b-vc14?-mt-x32-1_78.lib" -ErrorAction SilentlyContinue)) { $haveAll = $false }
    }

    if (-not $haveAll) {
        New-Item -ItemType Directory -Force $boostCache | Out-Null
        Get-ChildItem $boostCache -File -ErrorAction SilentlyContinue | Remove-Item -Force

        $tmp = Join-Path $env:RUNNER_TEMP "boost1478"
        New-Item -ItemType Directory -Force $tmp | Out-Null
        $zip = Join-Path $env:RUNNER_TEMP "boost_1_78_0.7z"
        if (-not (Test-Path $zip)) {
            Write-Host "== ดาวน์โหลดซอร์ส Boost 1.78"
            Invoke-WebRequest -Uri "https://archives.boost.io/release/1.78.0/source/boost_1_78_0.7z" -OutFile $zip
        }
        Write-Host "   ขนาด $((Get-Item $zip).Length) ไบต์"
        7z x $zip "-o$tmp\src" -y | Out-Null
        $src = Join-Path $tmp "src\boost_1_78_0"
        if (-not (Test-Path $src)) { throw "แตกไฟล์ซอร์ส Boost ไม่สำเร็จ" }

        $vsPath = & (Join-Path ${env:ProgramFiles(x86)} "Microsoft Visual Studio\Installer\vswhere.exe") -latest -products * -property installationPath
        $vcvars = Join-Path $vsPath "VC\Auxiliary\Build\vcvarsall.bat"
        Write-Host "   vcvars: $vcvars"

        # หา cl.exe ของ toolset 14.2 ก่อน (ให้ตรงกับ v142 ที่คอมไพล์ผ่านแล้ว) แล้วค่อย 14.3
        $candidates = @()
        foreach ($pat in @("14.2*", "14.3*")) {
            $cl = Get-ChildItem (Join-Path $vsPath "VC\Tools\MSVC") -Directory -Filter $pat -ErrorAction SilentlyContinue |
                  Sort-Object Name -Descending | Select-Object -First 1
            if ($cl) {
                $clExe = Join-Path $cl.FullName "bin\Hostx64\x86\cl.exe"
                if (Test-Path $clExe) { $candidates += [pscustomobject]@{ Version = $cl.Name; Cl = $clExe } }
            }
        }
        if ($candidates.Count -eq 0) { throw "ไม่พบ cl.exe (x86) ใน Visual Studio" }
        Write-Host ("   cl ที่ใช้ได้: " + (($candidates | ForEach-Object { $_.Version }) -join ", "))

        foreach ($cand in $candidates) {
            Write-Host "== build Boost ด้วย cl $($cand.Version)"
            # แปลงชื่อเวอร์ชัน MSVC (เช่น 14.29.30133) เป็นชื่อ toolset ของ b2 (14.2) และ vcvars (14.29)
            $vparts = $cand.Version.Split(".")
            $bjVer = "14." + $vparts[1].Substring(0, 1)
            $vcvarsVer = "14." + $vparts[1]
            $userJam = Join-Path $env:RUNNER_TEMP "user-config.jam"
            $jamText = "using msvc : $bjVer : `"" + $cand.Cl + "`" ;"
            Set-Content -Path $userJam -Value $jamText -Encoding ASCII
            Write-Host "   user-config.jam: $jamText"
            Write-Host "   vcvars เวอร์ชัน: $vcvarsVer"
            $bat = Join-Path $env:RUNNER_TEMP "build_boost.bat"
            $lines = @(
                "@echo off",
                "call `"$vcvars`" x86 -vcvars_ver=$vcvarsVer",
                "cd /d `"$src`"",
                "if not exist b2.exe call bootstrap.bat",
                "if exist project-config.jam del project-config.jam",
                "b2.exe --user-config=`"$userJam`" --ignore-site-config -j4 --with-thread --with-system --with-chrono --with-date_time variant=release link=static runtime-link=shared threading=multi address-model=32 toolset=msvc-$bjVer --stagedir=stage-boost stage",
                "exit /b %ERRORLEVEL%"
            )
            Set-Content -Path $bat -Value $lines -Encoding ASCII
            & cmd /c $bat 2>&1 | Tee-Object -FilePath (Join-Path $logDir ("boost-" + $cand.Version + ".log")) | Show-Logged

            $libs = @(Get-ChildItem (Join-Path $src "stage-boost\lib") -Filter "libboost_*-mt-x32-1_78.lib" -ErrorAction SilentlyContinue)
            Write-Host "   ได้ไลบรารี $($libs.Count) ไฟล์"
            if ($libs.Count -ge 4) {
                $libs | ForEach-Object { Copy-Item $_.FullName $boostCache -Force }
                Get-ChildItem (Join-Path $src "stage-boost\lib") -Filter "*.lib" | ForEach-Object { Remove-Item $_.FullName -Force }
                break
            }
            Get-Content (Join-Path $logDir ("boost-" + $cand.Version + ".log")) -ErrorAction SilentlyContinue |
                Select-String -Pattern 'error:|failed|exception|not building' | Select-Object -First 3 |
                ForEach-Object { Write-Anno ("[boost] " + $_.Line.Trim()) }
        }
    }

    Get-ChildItem $boostCache -Filter "libboost_*-mt-x32-1_78.lib" -ErrorAction SilentlyContinue |
        ForEach-Object { Copy-Item $_.FullName $libDir -Force }
    Get-ChildItem $boostCache -Filter "*.lib" -ErrorAction SilentlyContinue |
        ForEach-Object { Write-Host "   boost: $($_.Name)" }

    $threadLib = Get-ChildItem $libDir -Filter "libboost_thread-vc14?-mt-x32-1_78.lib" -ErrorAction SilentlyContinue |
                 Select-Object -First 1
    if (-not $threadLib) { throw "ไม่พบ libboost_thread (Boost 1.78 x32) — ดู buildlogs/boost-*.log" }
    if ($threadLib.Name -match "vc(\d{3})") { $script:preferredToolset = "v" + $Matches[1] }
    Write-Host "== Boost พร้อม: $($threadLib.Name) -> toolset $($script:preferredToolset)"

    # เผื่อบางโปรเจกต์ค้นหาใน $(SolutionDir)..\Bin และกันปัญหา path ไม่ตรง
    $binDir = Join-Path $clientRoot "Bin"
    New-Item -ItemType Directory -Force $binDir | Out-Null
    Get-ChildItem $boostCache -Filter "*.lib" -ErrorAction SilentlyContinue |
        ForEach-Object { Copy-Item $_.FullName $binDir -Force }
    $nLib = @(Get-ChildItem $libDir -Filter "libboost_*1_78.lib" -ErrorAction SilentlyContinue).Count
    $nBin = @(Get-ChildItem $binDir -Filter "libboost_*1_78.lib" -ErrorAction SilentlyContinue).Count
    Write-Output "::notice::BOOST toolset=$($script:preferredToolset) libs=$nLib bin=$nBin dir=$libDir"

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
    $t = $t -replace "#include <unistd\.h>\s*\r?\n", ""
    # Windows ไม่มี isatty — ใช้ค่าคงที่ 0 (โหมดไม่ interactive ซึ่งถูกต้องสำหรับอ่านไฟล์)
    $t = $t -replace "isatty\s*\(", "_ecc_isatty("
    if ($t -notmatch "#define _ecc_isatty") { $t = "#define _ecc_isatty(x) 0`r`n" + $t }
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
        # YYSTYPE_IS_TRIVIAL จำเป็นมาก: ถ้าไม่ define bison จะไม่เปิด stack relocation
        # ทำให้ไฟล์ .es ใหญ่ (Player.es/PlayerAnimator.es) ล้มด้วย "memory exhausted"
        & cl /nologo /EHsc /O2 "/DYYMAXDEPTH=1000000" "/DYYSTYPE_IS_TRIVIAL=1" "/DYY_NO_UNISTD_H" "/I$eccWork" "/I$eccInc" /Fe:ecc.exe `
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

    # 4.1) ogg / vorbis: บางคอนฟิกไม่ถูก build ผ่าน solution target -> สั่ง build ที่ไฟล์ .vcxproj ตรง ๆ
    foreach ($projRel in @("libogg\libogg_dynamic.vcxproj",
                           "libvorbis\libvorbis_dynamic.vcxproj",
                           "libvorbis\libvorbisfile_dynamic.vcxproj")) {
        $projPath = Join-Path $srcRoot $projRel
        if (-not (Test-Path $projPath)) { Write-Warning "ไม่พบ $projRel"; continue }
        $tag = [IO.Path]::GetFileNameWithoutExtension($projRel)
        Write-Host "`n===== MSBuild $projRel ====="
        & msbuild $projPath "/nologo" "/v:m" "/m" `
            "/p:Configuration=$Configuration" "/p:Platform=$Platform" `
            "/p:PlatformToolset=$toolset" "/p:WindowsTargetPlatformVersion=10.0" `
            "/p:SolutionDir=$srcRoot\" 2>&1 |
            Tee-Object -FilePath (Join-Path $logDir "libs-$tag-$toolset.log") | Show-Logged
        Write-Host "===== $tag exit = $LASTEXITCODE"
    }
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

    # 4.2) ถ้า ogg/vorbis ยังไม่ถูกสร้างจาก msbuild ให้คอมไพล์เองด้วย cl (ซอร์สเล็ก ~10 วินาที)
    if (-not (Test-Path (Join-Path $binDir "ogg.dll")) -or
        -not (Test-Path (Join-Path $binDir "vorbis.dll")) -or
        -not (Test-Path (Join-Path $binDir "vorbisfile.dll"))) {
        $oggDir = Join-Path $srcRoot "libogg"
        $vorDir = Join-Path $srcRoot "libvorbis"
        if ((Test-Path $oggDir) -and (Test-Path $vorDir)) {
            $oggObj = Join-Path $repoRoot "oggobj"
            New-Item -ItemType Directory -Force $oggObj | Out-Null
            Write-Host "`n== คอมไพล์ ogg / vorbis / vorbisfile ด้วย cl เอง"
            Push-Location $oggObj
            try {
                & cl /nologo /O2 /MD /LD "/D_USRDLL" "/DLIBOGG_EXPORTS" "/I$oggDir\include" `
                    "$oggDir\src\bitwise.c" "$oggDir\src\framing.c" `
                    "/Fe:$binDir\ogg.dll" "/link" "/DEF:$oggDir\ogg.def" "/IMPLIB:$oggObj\libogg.lib" 2>&1 |
                    Tee-Object -FilePath (Join-Path $logDir "ogg-cl.log") | Show-Logged
                Write-Host "   ogg.dll exit=$LASTEXITCODE"

                $vorNames = @("analysis","bitrate","block","codebook","envelope","floor0","floor1","info",
                              "lookup","lpc","lsp","mapping0","mdct","psy","registry","res0","sharedbook",
                              "smallft","synthesis","vorbisenc","window")
                $vorSrc = $vorNames | ForEach-Object { "$vorDir\lib\$_.c" }
                & cl /nologo /O2 /MD /LD "/D_USRDLL" "/I$vorDir\include" "/I$oggDir\include" @vorSrc `
                    "/Fe:$binDir\vorbis.dll" "/link" "/DEF:$vorDir\vorbis.def" `
                    "/IMPLIB:$oggObj\libvorbis.lib" "$oggObj\libogg.lib" 2>&1 |
                    Tee-Object -FilePath (Join-Path $logDir "vorbis-cl.log") | Show-Logged
                Write-Host "   vorbis.dll exit=$LASTEXITCODE"

                & cl /nologo /O2 /MD /LD "/D_USRDLL" "/I$vorDir\include" "/I$oggDir\include" `
                    "$vorDir\lib\vorbisfile.c" "/Fe:$binDir\vorbisfile.dll" "/link" `
                    "/DEF:$vorDir\vorbisfile.def" "/IMPLIB:$oggObj\libvorbisfile.lib" `
                    "$oggObj\libvorbis.lib" "$oggObj\libogg.lib" 2>&1 |
                    Tee-Object -FilePath (Join-Path $logDir "vorbisfile-cl.log") | Show-Logged
                Write-Host "   vorbisfile.dll exit=$LASTEXITCODE"
            } finally { Pop-Location }
        }
    }

    Write-Host "`n== ไฟล์ใน Bin =="
    Get-ChildItem $binDir -File | Sort-Object Name | ForEach-Object {
        Write-Host ("   {0,-28} {1,12}" -f $_.Name, $_.Length)
    }

    $wanted = @("Nksp.exe", "Engine.dll", "EntitiesMP.dll", "GameMP.dll", "Shaders.dll",
                "ogg.dll", "vorbis.dll", "vorbisfile.dll", "d3dx9_43.dll")

    # โปรเจกต์ ogg/vorbis วางไฟล์ไว้ที่ <project>\Release และคัดลอกเองด้วย $(InputName)
    # ซึ่งบางเวอร์ชันของ MSBuild ไม่มี macro นี้ -> คัดลอกซ้ำให้แน่ใจ
    # ชื่อจริงที่ vcxproj สร้างคือ libogg.dll / libvorbis.dll / libvorbisfile.dll
    # (ProjectName = libogg ฯลฯ) ไม่ใช่ libogg_dynamic.dll อย่างที่เคยสันนิษฐาน
    # แต่ตัวเกมต้องการชื่อสั้น ogg.dll / vorbis.dll / vorbisfile.dll
    $rename = @{
        "ogg.dll"        = @("libogg.dll", "libogg_dynamic.dll", "ogg.dll")
        "vorbis.dll"     = @("libvorbis.dll", "libvorbis_dynamic.dll", "vorbis.dll")
        "vorbisfile.dll" = @("libvorbisfile.dll", "libvorbisfile_dynamic.dll", "vorbisfile.dll")
    }
    foreach ($n in $wanted) {
        if (Test-Path (Join-Path $binDir $n)) { continue }
        $patterns = if ($rename.ContainsKey($n)) { $rename[$n] } else { @($n) }
        $hit = $null
        foreach ($pat in $patterns) {
            $hit = Get-ChildItem $srcRoot -Recurse -Filter $pat -ErrorAction SilentlyContinue |
                   Where-Object { $_.FullName -notlike "*\Bin\*" -and $_.Extension -in @(".dll", ".exe") } |
                   Select-Object -First 1
            if ($hit) { break }
        }
        if ($hit) {
            Copy-Item $hit.FullName (Join-Path $binDir $n) -Force
            Write-Host "   คัดลอก $($hit.Name) -> $n"
        }
    }

    # ตรวจทั้งชื่อไฟล์และความถูกต้องของ PE (x86) — ถ้า cl สำรองเขียนไฟล์ไม่เสร็จจะจับได้ตรงนี้
    $missing = @($wanted | Where-Object {
        $p = Join-Path $binDir $_
        -not (Test-Path -LiteralPath $p) -or -not (Test-PeBinary $p)
    })
    if ($missing.Count -gt 0) {
        throw ("ขาดไฟล์หรือไฟล์ไม่ใช่ PE x86: " + ($missing -join ', '))
    }
    $summary = @($wanted | ForEach-Object {
        $f = Get-Item (Join-Path $binDir $_)
        "$($f.Name)=$($f.Length)"
    }) -join " "
    Write-Output "::notice::CLIENT 9/9 OK: $summary"
    Write-Host "`nสร้างครบทุกไฟล์ที่ต้องการ (PE x86 ทั้ง 9 ไฟล์)"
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
    Emit-AudioLogDetail
    exit 1
}
