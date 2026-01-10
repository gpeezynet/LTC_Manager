param(
  [Parameter(Mandatory = $true)]
  [string]$Codename,
  [Parameter(Mandatory = $true)]
  [string]$Title
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$templateDir = Join-Path $repoRoot "docs\pitches\_TEMPLATE"
$destDir = Join-Path $repoRoot ("docs\pitches\{0}" -f $Codename)

if (-not (Test-Path -Path $templateDir -PathType Container)) {
  Write-Error "Template folder not found: $templateDir"
  exit 1
}

if (Test-Path -Path $destDir) {
  Write-Error "Destination already exists: $destDir"
  exit 1
}

Copy-Item -Path $templateDir -Destination $destDir -Recurse

$utf8NoBom = New-Object System.Text.UTF8Encoding $false
$required = @(
  "PITCH_ONE_PAGER.md",
  "SLICE_SPEC.md",
  "ACT1_LEVEL_GRAPH.md",
  "PLAYTEST_SCRIPT.md",
  "BUILD_TICKETS.md"
)

foreach ($file in $required) {
  $path = Join-Path $destDir $file
  if (-not (Test-Path -Path $path -PathType Leaf)) {
    Write-Error "Expected file missing: $path"
    exit 1
  }

  $content = Get-Content -Raw -Path $path
  $newline = "`n"
  if ($content -match "`r`n") {
    $newline = "`r`n"
  }

  $lines = $content -split "\r?\n"
  if ($lines.Length -gt 0) {
    $headerParts = $lines[0] -split " - ", 2
    if ($headerParts.Length -eq 2) {
      $lines[0] = "# $Title - $($headerParts[1])"
    } else {
      $lines[0] = "# $Title"
    }
  } else {
    $lines = @("# $Title")
  }

  $updated = $lines -join $newline
  [System.IO.File]::WriteAllText($path, $updated, $utf8NoBom)
}

Write-Host "Created pitch pack: $destDir"