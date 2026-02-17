/**
 * Dynamic API Service that uses menu-based URL patterns
 * Eliminates hardcoded API URLs by using the user's menu permissions
 * 
 * This service provides:
 * - Dynamic URL resolution based on menu permissions
 * - Automatic authentication handling
 * - Consistent error handling
 * - Fallback mechanisms for development
 */

// Define types for menu items
interface MenuItem {
  name: string;
  url_pattern: string;
  display_name: string;
  icon?: string;
  children?: MenuItem[];
  parent_id?: string;
  display_order?: number;
}

export interface ApiResponse<T = unknown> {
  data?: T;
  error?: string;
  message?: string;
  status: number;
}

// Service to make API calls using dynamic URL patterns from menu
class DynamicApiService {
  baseUrl: string;
  defaultHeaders: Record<string, string>;

  constructor() {
    this.baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';
    this.defaultHeaders = {
      'Content-Type': 'application/json',
    };
  }

  // Get authentication token
  private getToken(): string | null {
    return localStorage.getItem('access_token') || localStorage.getItem('authToken');
  }

  // Check if user is authenticated
  private isAuthenticated(): boolean {
    return !!this.getToken();
  }

  // Get headers with authentication
  private getHeaders(): Record<string, string> {
    const headers = { ...this.defaultHeaders };
    const token = this.getToken();
    
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
    
    return headers;
  }

  // Get menu items from localStorage (would be populated by the useUserMenu hook)
  getMenuItems(): MenuItem[] {
    const storedMenu = localStorage.getItem('userMenu');
    return storedMenu ? JSON.parse(storedMenu) : [];
  }

  // Set menu items in localStorage (called by components that fetch menu)
  setMenuItems(menuItems: MenuItem[]): void {
    localStorage.setItem('userMenu', JSON.stringify(menuItems));
  }

  // Get URL pattern from user's menu based on menu item name
  getUrlPattern(menuItemName: string): string | null {
    const menuItems = this.getMenuItems();
    
    // Flatten menu structure to find the specific menu item
    const findMenuItem = (items: MenuItem[]): MenuItem | null => {
      for (const item of items) {
        if (item.name === menuItemName) {
          return item;
        }
        if (item.children && item.children.length > 0) {
          const found = findMenuItem(item.children);
          if (found) return found;
        }
      }
      return null;
    };

    const menuItem = findMenuItem(menuItems);
    return menuItem ? menuItem.url_pattern : null;
  }

  // Generic API call method using dynamic URL patterns
  async callApi<T = unknown>(
    menuItemName: string, 
    method: string = 'GET', 
    data: Record<string, unknown> | null = null, 
    params: Record<string, string | number> = {}
  ): Promise<ApiResponse<T>> {
    const urlPattern = this.getUrlPattern(menuItemName);
    
    if (!urlPattern) {
      throw new Error(`No URL pattern found for menu item: ${menuItemName}`);
    }

    // For signup and other public endpoints, authentication is not required
    const isPublicEndpoint = menuItemName === 'signup';
    
    if (!isPublicEndpoint && !this.isAuthenticated()) {
      throw new Error('User not authenticated');
    }

    // Construct the full URL
    const url = `${this.baseUrl}${urlPattern}`;
    
    // Add query parameters if provided
    const queryString = new URLSearchParams(
      Object.entries(params).map(([key, value]) => [key, String(value)])
    ).toString();
    const fullUrl = queryString ? `${url}?${queryString}` : url;

    const options: RequestInit = {
      method,
      headers: this.getHeaders(),
    };

    if (data && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
      options.body = JSON.stringify(data);
    }

    try {
      const response = await fetch(fullUrl, options);
      
      const responseData: ApiResponse<T> = await response.json();
      responseData.status = response.status;
      
      if (!response.ok) {
        throw new Error(responseData.error || responseData.message || `API call failed: ${response.status}`);
      }
      
      return responseData;
    } catch (error) {
      console.error(`Error calling API for ${menuItemName}:`, error);
      throw error;
    }
  }

  // Specific methods for common operations
  async getData<T = unknown>(menuItemName: string, params: Record<string, string | number> = {}) {
    return this.callApi<T>(menuItemName, 'GET', null, params);
  }

  async postData<T = unknown>(menuItemName: string, data: Record<string, unknown>) {
    return this.callApi<T>(menuItemName, 'POST', data);
  }

  async putData<T = unknown>(menuItemName: string, data: Record<string, unknown>) {
    return this.callApi<T>(menuItemName, 'PUT', data);
  }

  async deleteData<T = unknown>(menuItemName: string) {
    return this.callApi<T>(menuItemName, 'DELETE');
  }
}

// Singleton instance
export const dynamicApiService = new DynamicApiService();

// Convenience methods for specific menu items
export const apiServices = {
  // Developer services
  getDbSchema: () => dynamicApiService.getData('view_db_schema'),
  getDbConfig: () => dynamicApiService.getData('view_db_config'),
  getApiKey: () => dynamicApiService.getData('view_api_key'),

  // Agent services  
  getAgents: (params: Record<string, string | number> = {}) => dynamicApiService.getData('view_agents', params),
  createAgent: (data: Record<string, unknown>) => dynamicApiService.postData('create_agent', data),
  
  // Template services
  getTemplates: (params: Record<string, string | number> = {}) => dynamicApiService.getData('view_templates', params),
  
  // User services
  getUsers: (params: Record<string, string | number> = {}) => dynamicApiService.getData('view_users', params),
  
  // Workspace services
  getWorkspaces: (params: Record<string, string | number> = {}) => dynamicApiService.getData('view_workspaces', params),
  
  // Signup service (special case)
  signup: (data: Record<string, unknown>) => dynamicApiService.postData('signup', data),
};

// Higher-order function to create dynamic service methods
export function createDynamicService(menuItemName: string) {
  return {
    get: (params: Record<string, string | number> = {}) => dynamicApiService.getData(menuItemName, params),
    post: (data: Record<string, unknown>) => dynamicApiService.postData(menuItemName, data),
    put: (data: Record<string, unknown>) => dynamicApiService.putData(menuItemName, data),
    delete: () => dynamicApiService.deleteData(menuItemName),
  };
}

// Example usage:
// const dbSchemaService = createDynamicService('view_db_schema');
// const data = await dbSchemaService.get();