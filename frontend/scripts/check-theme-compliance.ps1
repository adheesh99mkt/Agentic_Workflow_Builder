# Theme Compliance Checker for Windows (PowerShell)
# Checks for remaining hardcoded color references in the codebase

Write-Host "=== THEME COMPLIANCE CHECK ===" -ForegroundColor Cyan
Write-Host "Scanning for hardcoded color references..." -ForegroundColor Gray
Write-Host ""

# Colors to check for (professional palette only)
$HardcodedColors = @(
    "red-", "blue-", "green-", "yellow-", "purple-", "pink-", "indigo-",
    "gray-", "zinc-", "slate-", "stone-", "neutral-", "amber-", "orange-",
    "lime-", "emerald-", "teal-", "cyan-", "sky-", "violet-", "fuchsia-", "rose-"
)

# Initialize counters
$TotalFiles = 0
$FilesWithIssues = 0
$TotalIssues = 0

# Function to check a single file
function Check-File {
    param([string]$FilePath)
    
    $IssuesFound = 0
    $Content = Get-Content $FilePath -Raw
    
    foreach ($Color in $HardcodedColors) {
        # Look for color references
        $Patterns = @(
            "text-$Color\d+",
            "bg-$Color\d+",
            "border-$Color\d+",
            "ring-$Color\d+"
        )
        
        foreach ($Pattern in $Patterns) {
            if ($Content -match $Pattern) {
                # Check if it's NOT part of theme variables
                $ThemePattern = "var\(--|themeColors|themeVariants"
                if ($Content -notmatch $ThemePattern) {
                    if ($IssuesFound -eq 0) {
                        Write-Host "📁 $FilePath" -ForegroundColor Yellow
                        $script:FilesWithIssues++
                    }
                    
                    $Matches = [regex]::Matches($Content, $Pattern) | Select-Object -First 5
                    $FoundColors = ($Matches | ForEach-Object { $_.Value }) -join " "
                    Write-Host "  ⚠️  Found: $FoundColors" -ForegroundColor Red
                    $IssuesFound++
                    $script:TotalIssues++
                }
            }
        }
    }
    
    if ($IssuesFound -gt 0) {
        Write-Host ""
    }
}

# Main scanning function
function Scan-Directory {
    param([string]$Directory)
    
    # Get all TypeScript/JavaScript files
    $Files = Get-ChildItem -Path $Directory -Include "*.tsx", "*.ts", "*.jsx", "*.js" -Recurse | 
             Where-Object {
                 $_.FullName -notlike "*node_modules*" -and
                 $_.FullName -notlike "*dist*" -and
                 $_.FullName -notlike "*build*" -and
                 $_.FullName -notlike "*\.git*" -and
                 $_.Name -ne "theme-utils.ts" -and
                 $_.Name -ne "theme-validation.ts"
             }
    
    foreach ($File in $Files) {
        $TotalFiles++
        Check-File -FilePath $File.FullName
    }
}

# Run the scan
Write-Host "🔍 Scanning src/ directory..." -ForegroundColor Gray
Scan-Directory -Directory "src"

Write-Host "=== SCAN COMPLETE ===" -ForegroundColor Cyan
Write-Host "Files checked: $TotalFiles"
Write-Host "Files with issues: $FilesWithIssues" 
Write-Host "Total issues found: $TotalIssues"
Write-Host ""

if ($TotalIssues -eq 0) {
    Write-Host "✅ All files appear to be theme-compliant!" -ForegroundColor Green
    Write-Host "No hardcoded color references found." -ForegroundColor Green
    exit 0
} else {
    Write-Host "❌ Found $TotalIssues issues in $FilesWithIssues files" -ForegroundColor Red
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "1. Review the files listed above" -ForegroundColor Gray
    Write-Host "2. Replace hardcoded colors with theme variables" -ForegroundColor Gray
    Write-Host "3. Use themeColors and themeVariants from theme-utils" -ForegroundColor Gray
    Write-Host "4. Run this script again to verify fixes" -ForegroundColor Gray
    exit 1
}