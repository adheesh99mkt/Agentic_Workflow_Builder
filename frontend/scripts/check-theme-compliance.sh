#!/bin/bash

# Theme Compliance Checker
# Checks for remaining hardcoded color references in the codebase

echo "=== THEME COMPLIANCE CHECK ==="
echo "Scanning for hardcoded color references..."
echo ""

# Colors to check for (professional palette only)
HARDCODED_COLORS=(
  "red-" "blue-" "green-" "yellow-" "purple-" "pink-" "indigo-" 
  "gray-" "zinc-" "slate-" "stone-" "neutral-" "amber-" "orange-" 
  "lime-" "emerald-" "teal-" "cyan-" "sky-" "violet-" "fuchsia-" "rose-"
)

# File extensions to check
EXTENSIONS=("tsx" "ts" "jsx" "js")

# Directories to exclude
EXCLUDE_DIRS=("node_modules" "dist" "build" ".git")

# Initialize counters
total_files=0
files_with_issues=0
total_issues=0

# Function to check a single file
check_file() {
  local file="$1"
  local issues_found=0
  
  # Check for each hardcoded color pattern
  for color in "${HARDCODED_COLORS[@]}"; do
    # Look for color references that aren't part of theme variables
    if grep -q "text-${color}\|bg-${color}\|border-${color}\|ring-${color}" "$file" 2>/dev/null; then
      # Filter out legitimate theme variable references
      if ! grep -q "text-${color}\|bg-${color}\|border-${color}\|ring-${color}" "$file" | grep -q "var(--\|themeColors\|themeVariants"; then
        if [ $issues_found -eq 0 ]; then
          echo "📁 $file"
          files_with_issues=$((files_with_issues + 1))
        fi
        echo "  ⚠️  Found: $(grep -o "text-${color}[0-9]*\|bg-${color}[0-9]*\|border-${color}[0-9]*\|ring-${color}[0-9]*" "$file" | head -5 | tr '\n' ' ')"
        issues_found=$((issues_found + 1))
        total_issues=$((total_issues + 1))
      fi
    fi
  done
  
  if [ $issues_found -gt 0 ]; then
    echo ""
  fi
}

# Main scanning function
scan_directory() {
  local dir="$1"
  
  # Find all matching files
  find "$dir" -type f \( -name "*.tsx" -o -name "*.ts" -o -name "*.jsx" -o -name "*.js" \) \
    -not -path "*/node_modules/*" \
    -not -path "*/dist/*" \
    -not -path "*/build/*" \
    -not -path "*/.git/*" \
    -not -path "*/theme-utils.ts" \
    -not -path "*/theme-validation.ts" | while read -r file; do
    
    total_files=$((total_files + 1))
    check_file "$file"
  done
}

# Run the scan
echo "🔍 Scanning src/ directory..."
scan_directory "src"

echo "=== SCAN COMPLETE ==="
echo "Files checked: $total_files"
echo "Files with issues: $files_with_issues"
echo "Total issues found: $total_issues"

if [ $total_issues -eq 0 ]; then
  echo "✅ All files appear to be theme-compliant!"
  echo "No hardcoded color references found."
  exit 0
else
  echo "❌ Found $total_issues issues in $files_with_issues files"
  echo ""
  echo "Next steps:"
  echo "1. Review the files listed above"
  echo "2. Replace hardcoded colors with theme variables"
  echo "3. Use themeColors and themeVariants from theme-utils"
  echo "4. Run this script again to verify fixes"
  exit 1
fi