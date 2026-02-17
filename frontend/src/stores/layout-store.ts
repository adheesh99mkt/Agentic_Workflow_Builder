import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { LayoutConfig, LayoutState, LayoutActions } from '../config/theme-types';
import { predefinedLayouts } from '../config/layout-types';

// Default layout
const defaultLayout: LayoutConfig = predefinedLayouts[0];

const useLayoutStore = create<LayoutState & LayoutActions>()(
  persist(
    (set, get) => ({
      // State
      currentLayout: defaultLayout,
      availableLayouts: predefinedLayouts,
      layoutPreferences: {},
      isLayoutEditorOpen: false,
      previewLayout: null,

      // Actions
      setLayout: (layoutId: string) => {
        const layout = get().availableLayouts.find(l => l.id === layoutId);
        if (layout) {
          set({ currentLayout: layout, previewLayout: null });
          // Apply layout to document
          get().applyLayout(layout);
        }
      },

      updateLayout: (layoutId: string, updates) => {
        set(state => ({
          availableLayouts: state.availableLayouts.map(layout => 
            layout.id === layoutId ? { ...layout, ...updates } : layout
          ),
          currentLayout: state.currentLayout.id === layoutId 
            ? { ...state.currentLayout, ...updates }
            : state.currentLayout,
          previewLayout: state.previewLayout?.id === layoutId
            ? { ...state.previewLayout, ...updates }
            : state.previewLayout
        }));
      },

      openLayoutEditor: () => set({ isLayoutEditorOpen: true }),
      closeLayoutEditor: () => set({ isLayoutEditorOpen: false }),
      
      setPreviewLayout: (layout) => set({ previewLayout: layout }),
      
      applyLayout: (layout) => {
        // Apply layout classes to document root
        const root = document.documentElement;
        
        // Remove existing layout classes
        const existingLayoutClasses = Array.from(root.classList).filter(cls => 
          cls.startsWith('layout-')
        );
        root.classList.remove(...existingLayoutClasses);
        
        // Add new layout class
        root.classList.add(`layout-${layout.id}`);
        
        // Apply custom classes if defined
        if (layout.customClasses) {
          Object.values(layout.customClasses).forEach(className => {
            root.classList.add(className);
          });
        }
        
        // Store current layout
        localStorage.setItem('current-layout', layout.id);
      }
    }),
    {
      name: 'layout-storage',
      partialize: (state) => ({
        currentLayout: state.currentLayout,
        layoutPreferences: state.layoutPreferences
      })
    }
  )
);

export default useLayoutStore;