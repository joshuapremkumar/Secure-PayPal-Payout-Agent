import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import DebugApp from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <DebugApp />
  </StrictMode>,
)
