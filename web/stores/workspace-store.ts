import { create } from 'zustand'

interface WorkspaceState {
  compact: boolean
  toggleCompact: () => void
}

export const useWorkspaceStore = create<WorkspaceState>((set) => ({
  compact: false,
  toggleCompact: () => set((state) => ({ compact: !state.compact })),
}))
