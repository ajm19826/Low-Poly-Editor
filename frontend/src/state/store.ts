import { create } from 'zustand'

export type Page = 'Home' | 'New Video' | 'Projects' | 'Characters' | 'Voice Library' | 'Scene Editor' | '3D Preview' | 'Render Queue' | 'Tutorial' | 'Asset Library' | 'Settings' | 'Model Manager'

interface AppState {
  page: Page
  setPage: (page: Page) => void
}

export const useAppStore = create<AppState>((set) => ({
  page: 'Home',
  setPage: (page) => set({ page }),
}))
