// Simple test to check what menu data the frontend receives
// This would be added to the Sidebar component for debugging

console.log("=== MENU DEBUG INFO ===");
console.log("User object:", user);
console.log("Menu items from backend:", user?.menuItems);
console.log("Menu items type:", typeof user?.menuItems);
console.log("Menu items length:", user?.menuItems?.length);

// Check for developer category specifically
const menuItems = user?.menuItems || [];
const developerCategory = menuItems.find(item => item.name === 'developer');
console.log("Developer category:", developerCategory);
if (developerCategory) {
    console.log("Developer children:", developerCategory.children);
    console.log("Developer children count:", developerCategory.children?.length);
} else {
    console.log("No developer category found!");
    console.log("All categories:", menuItems.map(item => item.name));
}

// Check if we're in expanded state
console.log("Expanded categories:", expandedCategories);
console.log("Is developer expanded:", expandedCategories.has('cat_developer'));