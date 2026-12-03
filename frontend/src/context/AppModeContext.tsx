import { createContext, useContext } from 'react'
export interface AppModeContextValue { demoMode: boolean; setDemoMode: (value: boolean) => void }
export const AppModeContext = createContext<AppModeContextValue>({ demoMode: false, setDemoMode: () => undefined })
export const useAppMode = () => useContext(AppModeContext)
