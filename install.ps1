param(
    [switch]$Link,
    [switch]$Force
)

# Install every skills\<name> into $HOME\.claude\skills\<name>.
# -Link creates symbolic links (requires Developer Mode or admin).
# Default is copy.

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Dest = Join-Path $HOME ".claude\skills"
New-Item -ItemType Directory -Force $Dest | Out-Null

Get-ChildItem (Join-Path $Root "skills") -Directory | ForEach-Object {
    $name = $_.Name
    $target = Join-Path $Dest $name
    if (Test-Path $target) {
        if (-not $Force) {
            Write-Host "skip $name (exists; use -Force to replace)"
            return
        }
        Remove-Item -Recurse -Force $target
    }
    if ($Link) {
        New-Item -ItemType SymbolicLink -Path $target -Target $_.FullName | Out-Null
        Write-Host "link $name -> $($_.FullName)"
    } else {
        Copy-Item -Recurse $_.FullName $target
        Write-Host "copy $name -> $target"
    }
}

Write-Host "done. skills installed in $Dest"
