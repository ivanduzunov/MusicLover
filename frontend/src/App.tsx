import { Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { ArtistAlbumsPage } from "./pages/ArtistAlbumsPage";
import { ArtistSetlistsPage } from "./pages/ArtistSetlistsPage";
import { HomePage } from "./pages/HomePage";
import { LoginPage } from "./pages/LoginPage";
import { MyArtistsPage } from "./pages/MyArtistsPage";

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/my-artists"
          element={
            <ProtectedRoute>
              <MyArtistsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/my-artists/:artistId/albums"
          element={
            <ProtectedRoute>
              <ArtistAlbumsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/my-artists/:artistId/setlists"
          element={
            <ProtectedRoute>
              <ArtistSetlistsPage />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  );
}

export default App;
