import { Link, Navigate, Route, Routes } from "react-router-dom";
import { MapViewerPage } from "./pages/MapViewerPage";
import { NewWorldPage } from "./pages/NewWorldPage";
import { SavedWorldsPage } from "./pages/SavedWorldsPage";

export function App() {
  return (
    <div className="min-h-screen bg-slate-100 text-slate-900">
      <header className="border-b bg-white p-4 shadow-sm">
        <nav className="mx-auto flex max-w-4xl gap-6 text-sm font-medium">
          <Link to="/new-world">New World</Link>
          <Link to="/saved-worlds">Saved Worlds</Link>
          <Link to="/map">Map Viewer</Link>
        </nav>
      </header>
      <main className="mx-auto max-w-4xl p-6">
        <Routes>
          <Route path="/" element={<Navigate to="/new-world" replace />} />
          <Route path="/new-world" element={<NewWorldPage />} />
          <Route path="/saved-worlds" element={<SavedWorldsPage />} />
          <Route path="/map" element={<MapViewerPage />} />
        </Routes>
      </main>
    </div>
  );
}
