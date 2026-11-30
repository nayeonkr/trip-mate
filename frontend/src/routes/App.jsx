import { Navigate, Route, Routes } from 'react-router'
import PlaceList from './PlaceList.jsx'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/places" replace />} />
      <Route path="/places" element={<PlaceList />} />
    </Routes>
  )
}
