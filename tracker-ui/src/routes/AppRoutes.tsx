import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import App from '../App'

function AppRoutes() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/records" replace />} />
        <Route path="/*" element={<App />} />
      </Routes>
    </BrowserRouter>
  )
}

export default AppRoutes