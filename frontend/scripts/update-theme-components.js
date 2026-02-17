#!/usr/bin/env node
/* eslint-disable no-undef */

// Systematic Theme Update Script
// Usage: node scripts/update-theme-components.js [--dry-run] [--target=pages|components|hooks]

const fs = require('fs');
const path = require('path');

// Configuration
const PROJECT_ROOT = path.join(__dirname, '..');
const SRC_DIR = path.join(PROJECT_ROOT, 'src');
const THEME_UTILS_PATH = path.join(SRC_DIR, 'lib', 'theme-utils.ts');

// Professional color mappings for common hardcoded colors
const COLOR_MAPPINGS = {
  // Slate/gray colors
  'slate-50': 'background',
  'slate-100': 'muted',
  'slate-200': 'border',
  'slate-300': 'border',
  'slate-400': 'muted-foreground',
  'slate-500': 'muted',
  'slate-600': 'muted-foreground',
  'slate-700': 'foreground',
  'slate-800': 'card',
  'slate-900': 'foreground',
  
  // Semantic colors
  'red-500': 'error',
  'red-600': 'error',
  'red-400': 'error-foreground',
  'green-500': 'success',
  'green-600': 'success',
  'green-400': 'success-foreground',
  'yellow-500': 'warning',
  'yellow-600': 'warning',
  'yellow-400': 'warning-foreground',
  'blue-500': 'info',
  'blue-600': 'info',
  'blue-400': 'info-foreground',
  'purple-500': 'accent',
  'purple-600': 'accent',
  'purple-400': 'accent-foreground',
  'amber-500': 'warning',
  'amber-600': 'warning',
  'amber-400': 'warning-foreground',
  'zinc-900': 'foreground',
  'zinc-800': 'card',
  'zinc-700': 'foreground',
  'zinc-600': 'muted-foreground',
  'zinc-500': 'muted',
  'zinc-400': 'muted-foreground',
  'zinc-300': 'border',
  'zinc-200': 'border',
  'zinc-100': 'muted',
  'zinc-50': 'background',
};

// Component categories to process
const CATEGORIES = {
  components: {
    path: path.join(SRC_DIR, 'components'),
    extensions: ['.tsx', '.ts'],
    exclude: ['theme', 'ui/index.ts'] // Skip theme components and index files
  },
  pages: {
    path: path.join(SRC_DIR, 'pages'),
    extensions: ['.tsx', '.ts'],
    exclude: []
  },
  hooks: {
    path: path.join(SRC_DIR, 'hooks'),
    extensions: ['.tsx', '.ts'],
    exclude: []
  }
};

// Utility functions
function readFileSync(filePath) {
  try {
    return fs.readFileSync(filePath, 'utf8');
  } catch (error) {
    console.error(`Error reading file ${filePath}:`, error.message);
    return null;
  }
}

function writeFileSync(filePath, content) {
  try {
    fs.writeFileSync(filePath, content, 'utf8');
    return true;
  } catch (error) {
    console.error(`Error writing file ${filePath}:`, error.message);
    return false;
  }
}

function findFiles(dir, extensions, exclude = []) {
  let results = [];
  
  try {
    const files = fs.readdirSync(dir);
    
    files.forEach(file => {
      const filePath = path.join(dir, file);
      const stat = fs.statSync(filePath);
      
      // Skip excluded paths
      if (exclude.some(ex => filePath.includes(ex))) {
        return;
      }
      
      if (stat.isDirectory()) {
        results = results.concat(findFiles(filePath, extensions, exclude));
      } else if (extensions.some(ext => file.endsWith(ext))) {
        results.push(filePath);
      }
    });
  } catch (error) {
    console.error(`Error reading directory ${dir}:`, error.message);
  }
  
  return results;
}

function convertHardcodedColors(content) {
  let modified = false;
  let newContent = content;
  
  // Convert text colors
  Object.entries(COLOR_MAPPINGS).forEach(([hardcoded, themeVar]) => {
    const textPattern = new RegExp(`text-${hardcoded}`, 'g');
    if (textPattern.test(newContent)) {
      newContent = newContent.replace(textPattern, `text-${themeVar}`);
      modified = true;
    }
    
    const bgPattern = new RegExp(`bg-${hardcoded}`, 'g');
    if (bgPattern.test(newContent)) {
      newContent = newContent.replace(bgPattern, `bg-${themeVar}`);
      modified = true;
    }
    
    const borderPattern = new RegExp(`border-${hardcoded}`, 'g');
    if (borderPattern.test(newContent)) {
      newContent = newContent.replace(borderPattern, `border-${themeVar}`);
      modified = true;
    }
  });
  
  return { content: newContent, modified };
}

function addThemeImports(content, filePath) {
  // Check if theme imports already exist
  if (content.includes('themeColors') || content.includes('themeVariants')) {
    return content;
  }
  
  // Add theme imports after React import
  const importPattern = /import\s+React.*from\s+['"]react['"];/;
  if (importPattern.test(content)) {
    const themeImport = `\nimport { themeColors, themeVariants } from "../lib/theme-utils";`;
    return content.replace(importPattern, match => `${match}${themeImport}`);
  }
  
  return content;
}

function processFile(filePath, dryRun = false) {
  console.log(`Processing: ${filePath}`);
  
  const originalContent = readFileSync(filePath);
  if (!originalContent) return false;
  
  let content = originalContent;
  let modified = false;
  
  // Convert hardcoded colors
  const colorConversion = convertHardcodedColors(content);
  if (colorConversion.modified) {
    content = colorConversion.content;
    modified = true;
  }
  
  // Add theme imports if colors were converted
  if (modified) {
    const contentWithImports = addThemeImports(content, filePath);
    if (contentWithImports !== content) {
      content = contentWithImports;
      modified = true;
    }
  }
  
  // Write changes if file was modified
  if (modified && !dryRun) {
    if (writeFileSync(filePath, content)) {
      console.log(`✓ Updated: ${filePath}`);
      return true;
    } else {
      console.error(`✗ Failed to update: ${filePath}`);
      return false;
    }
  } else if (modified && dryRun) {
    console.log(`Would update: ${filePath}`);
    return true;
  }
  
  return false;
}

function processCategory(categoryName, config, dryRun = false) {
  console.log(`\n=== Processing ${categoryName.toUpperCase()} ===`);
  
  const files = findFiles(config.path, config.extensions, config.exclude);
  console.log(`Found ${files.length} files to process`);
  
  let processed = 0;
  let updated = 0;
  
  files.forEach(filePath => {
    processed++;
    if (processFile(filePath, dryRun)) {
      updated++;
    }
  });
  
  console.log(`Processed: ${processed} files, Updated: ${updated} files`);
  return updated;
}

// Main execution
function main() {
  const args = process.argv.slice(2);
  const dryRun = args.includes('--dry-run');
  const target = args.find(arg => arg.startsWith('--target='))?.split('=')[1];
  
  console.log('=== SYSTEMATIC THEME UPDATE SCRIPT ===');
  console.log(`Mode: ${dryRun ? 'DRY RUN' : 'ACTUAL UPDATE'}`);
  console.log(`Target: ${target || 'ALL CATEGORIES'}`);
  console.log('');
  
  if (dryRun) {
    console.log('This is a dry run - no files will be modified');
    console.log('');
  }
  
  let totalUpdated = 0;
  
  if (target) {
    if (CATEGORIES[target]) {
      totalUpdated = processCategory(target, CATEGORIES[target], dryRun);
    } else {
      console.error(`Unknown target: ${target}`);
      console.log('Available targets:', Object.keys(CATEGORIES).join(', '));
      process.exit(1);
    }
  } else {
    // Process all categories
    Object.entries(CATEGORIES).forEach(([name, config]) => {
      totalUpdated += processCategory(name, config, dryRun);
    });
  }
  
  console.log('\n=== SUMMARY ===');
  console.log(`Total files updated: ${totalUpdated}`);
  
  if (dryRun) {
    console.log('\nTo apply these changes, run without --dry-run flag');
  }
}

// Run the script
if (require.main === module) {
  main();
}

module.exports = {
  processFile,
  processCategory,
  findFiles,
  COLOR_MAPPINGS
};