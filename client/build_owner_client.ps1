# client/build_owner_client.ps1
# คอมไพล์ซอร์สไคลเอนต์จริงของผู้ใช้ (lastchaos-source-client-november-2018) บน windows-2022
#   pwsh -NoProfile -File client/build_owner_client.ps1 -SourceRoot src\lastchaos-source-client-november-2018
param(
    [Parameter(Mandatory = $true)][string]$SourceRoot,
    [string]$OutDir = "dist/client-owner",
    [string]$Platform = "Win32"
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path $SourceRoot).Path
$logDir = Join-Path (Get-Location).Path "buildlogs-owner"
New-Item -ItemType Directory -Force $logDir | Out-Null

function Anno([string]$tag, [string]$text, [int]$limit = 2800) {
    $t = ($text -replace "`r", ' ' -replace "`n", ' | ' -replace '%', '%25')
    for ($i = 0; $i -lt [Math]::Min($t.Length, $limit * 4); $i += $limit) {
        Write-Output ("::notice::" + $tag + " " + $t.Substring($i, [Math]::Min($limit, $t.Length - $i)))
    }
}

Write-Host "== source root: $root"
$allSln = @(Get-ChildItem $root -Filter *.sln -Recurse -File | Where-Object { $_.FullName -notmatch '\\3rdparty\\' })
Anno 'SLN' (($allSln | ForEach-Object { $_.FullName.Substring($root.Length) }) -join ' | ')
$allProj = @(Get-ChildItem $root -Filter *.vcxproj -Recurse -File | Where-Object { $_.FullName -notmatch '\\3rdparty\\' })
Anno 'PROJ' (($allProj | ForEach-Object { $_.FullName.Substring($root.Length) }) -join ' | ')

# เลือกโซลูชันที่มีโปรเจกต์ Nksp/Engine อยู่ข้าง ๆ
$sln = $null
foreach ($candidate in $allSln) {
    $dir = $candidate.DirectoryName
    if (Test-Path (Join-Path $dir 'Nksp\Nksp.vcxproj')) { $sln = $candidate; break }
    if (Test-Path (Join-Path $dir 'Nksp')) { $sln = $candidate; break }
}
if (!$sln) {
    foreach ($candidate in $allSln) {
        $text = Get-Content $candidate.FullName -Raw
        if ($text -match 'Nksp' -and $text -match 'Engine') { $sln = $candidate; break }
    }
}
if (!$sln) { throw 'ไม่พบโซลูชันของไคลเอนต์ (ที่มี Nksp + Engine)' }
Write-Host "== solution: $($sln.FullName)"
Anno 'CONFIGS' ((Select-String -Path $sln.FullName -Pattern '=\s*(Debug|Release|[A-Za-z]+Release)\|' -AllMatches).Matches.Value -join ' | ')

$configs = @('THAILIVE', 'FinalRelease', 'Release')
$ok = $false
foreach ($cfg in $configs) {
    $log = Join-Path $logDir ("build-$cfg.log")
    Write-Host "`n===== msbuild $cfg|$Platform ====="
    & msbuild $sln.FullName /m /nologo /v:m "/p:Configuration=$cfg" "/p:Platform=$Platform" /p:PlatformToolset=v142 /p:WindowsTargetPlatformVersion=10.0 /p:TreatWarningAsError=false 2>&1 |
        Tee-Object -FilePath $log | ForEach-Object { Write-Host $_ }
    $rc = $LASTEXITCODE
    Write-Host "===== $cfg exit=$rc"
    if ($rc -eq 0) { $ok = $true; break }
    $hits = Select-String -Path $log -Pattern 'error [A-Z]+[0-9]+|error MSB|fatal error' -AllMatches | Select-Object -First 6
    Anno 'ERR' (($hits | ForEach-Object { $_.Line.Trim() }) -join ' | ')
}
if (!$ok) {
    Write-Host '== ลองคอมไพล์เฉพาะโปรเจกต์ที่ต้องใช้ (Engine/EntitiesMP/GameMP/Nksp)'
    $targets = @('Engine\Engine_2010.vcxproj', 'EntitiesMP\EntitiesMP_2010.vcxproj',
                 'GameMP\GameMP_2010.vcxproj', 'Nksp\Nksp_2010.vcxproj', 'Classes\Classes_2010.vcxproj')
    foreach ($cfg in @('FinalRelease', 'Release')) {
        $allok = $true
        foreach ($t in $targets) {
            $proj = Join-Path $root $t
            if (!(Test-Path $proj)) { Write-Host "ข้าม (ไม่มี): $t"; continue }
            $log = Join-Path $logDir ("proj-" + (Split-Path $t -Leaf) + "-$cfg.log")
            & msbuild $proj /m /nologo /v:m "/p:Configuration=$cfg" "/p:Platform=$Platform" /p:PlatformToolset=v142 /p:WindowsTargetPlatformVersion=10.0 /p:TreatWarningAsError=false 2>&1 |
                Tee-Object -FilePath $log | ForEach-Object { Write-Host $_ }
            if ($LASTEXITCODE -ne 0) {
                $allok = $false
                $hits = Select-String -Path $log -Pattern 'error [A-Z]+[0-9]+|error MSB' -AllMatches | Select-Object -First 4
                Anno 'ERR' ((Split-Path $t -Leaf) + ': ' + (($hits | ForEach-Object { $_.Line.Trim() }) -join ' | '))
            }
        }
        if ($allok) { $ok = $true; break }
    }
}
if (!$ok) { throw 'คอมไพล์ไม่ผ่านทุก configuration' }

New-Item -ItemType Directory -Force $OutDir | Out-Null
$bins = @(Get-ChildItem $root -Include *.exe, *.dll -Recurse -File |
          Where-Object { $_.FullName -match '\\(Bin|Release|LCRelease)\\' -and $_.Length -gt 20480 })
Anno 'BINS' (($bins | ForEach-Object { $_.Name + '=' + $_.Length }) -join ' | ')
foreach ($b in $bins) { Copy-Item $b.FullName $OutDir -Force }
Get-ChildItem $OutDir | ForEach-Object { Write-Host ("dist: " + $_.Name + " " + $_.Length) }
if (!(Test-Path (Join-Path $OutDir 'Nksp.exe'))) { throw 'ไม่พบ Nksp.exe ในผลลัพธ์' }
