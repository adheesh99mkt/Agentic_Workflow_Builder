// React hooks for dynamic API service
// Provides easy-to-use hooks for common API operations

import { useState, useCallback, useEffect } from 'react';
import { dynamicApiService } from '../services/dynamic-api-service';

// Generic hook for dynamic API calls
export function useDynamicApi<T = unknown>(
  menuItemName: string, 
  autoFetch = false, 
  initialParams: Record<string, string | number> = {}
) {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async (params: Record<string, string | number> = {}) => {
    if (!menuItemName) {
      setError('Menu item name is required');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await dynamicApiService.getData<T>(menuItemName, params);
      setData(response.data || null);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An unknown error occurred';
      setError(errorMessage);
      console.error(`Error fetching data for ${menuItemName}:`, err);
    } finally {
      setLoading(false);
    }
  }, [menuItemName]);

  const mutate = useCallback(async (data: Record<string, unknown>) => {
    setLoading(true);
    setError(null);

    try {
      const response = await dynamicApiService.postData<T>(menuItemName, data);
      setData(response.data || null);
      return response;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An unknown error occurred';
      setError(errorMessage);
      console.error(`Error mutating data for ${menuItemName}:`, err);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [menuItemName]);

  const deleteItem = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await dynamicApiService.deleteData<T>(menuItemName);
      setData(null);
      return response;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An unknown error occurred';
      setError(errorMessage);
      console.error(`Error deleting data for ${menuItemName}:`, err);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [menuItemName]);

  // Auto-fetch on mount if enabled
  const paramsString = JSON.stringify(initialParams);
  
  useEffect(() => {
    if (autoFetch && menuItemName) {
      fetchData(initialParams);
    }
  }, [autoFetch, menuItemName, fetchData, paramsString]);

  return {
    data,
    loading,
    error,
    refetch: fetchData,
    mutate,
    deleteItem,
  };
}

// Specialized hooks for common operations

export function useUsers(params?: Record<string, string | number>) {
  return useDynamicApi('view_users', true, params);
}

export function useWorkspaces(params?: Record<string, string | number>) {
  return useDynamicApi('view_workspaces', true, params);
}

export function useAgents(params?: Record<string, string | number>) {
  return useDynamicApi('view_agents', true, params);
}

export function useTemplates(params?: Record<string, string | number>) {
  return useDynamicApi('view_templates', true, params);
}

export function useConsumers(params?: Record<string, string | number>) {
  return useDynamicApi('view_consumers', true, params);
}

export function useSignup() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const signup = useCallback(async (data: Record<string, unknown>) => {
    setLoading(true);
    setError(null);

    try {
      const response = await dynamicApiService.postData('signup', data);
      return response;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Signup failed';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return { signup, loading, error };
}

export function useDbSchema() {
  return useDynamicApi('view_db_schema', true);
}

export function useDbConfig() {
  return useDynamicApi('view_db_config', true);
}

export function useApiKey() {
  return useDynamicApi('view_api_key', true);
}