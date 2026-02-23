import api from './api';

export interface ThemeConfig {
  primary_hsl: string; // e.g. "222 47% 20%"
  template: string;    // "classic" | "minimal" | "enterprise" | "modern" | "compact"
}

export interface WorkspaceThemeItem {
  id: string;
  name: string;
  is_consumer: boolean;
  status: string;       // "active" | "suspended" | "inactive"
  child_count?: number;
  theme_config?: ThemeConfig;
}

export const themeService = {
  /** Get active theme config for the current workspace. */
  getCurrent: async (): Promise<ThemeConfig> => {
    const res = await api.get('/theme/current');
    return res.data;
  },

  /**
   * List workspaces available for theme distribution.
   *   platform_admin  → consumer workspaces (is_consumer = true)
   *   consumer_admin  → child tenant workspaces (parent_workspace_id = own)
   */
  listTargetWorkspaces: async (): Promise<WorkspaceThemeItem[]> => {
    const res = await api.get('/theme/workspaces');
    return res.data;
  },

  /**
   * Apply theme to workspace(s).
   *   platform_admin:  pass targetWorkspaceIds to cascade to selected consumer workspaces
   *   consumer_admin:  targetWorkspaceIds ignored — cascades automatically to all children
   */
  apply: async (
    config: ThemeConfig,
    targetWorkspaceIds?: string[],
  ): Promise<{ updated: string[]; count: number }> => {
    const res = await api.post('/theme/apply', {
      config,
      target_workspace_ids: targetWorkspaceIds ?? null,
    });
    return res.data;
  },
};
