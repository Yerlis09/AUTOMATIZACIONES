// App.tsx
import { BrowserRouter, Route, Routes, Navigate } from "react-router-dom";
import { ToastContainer } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";

/* Screens */
import LoginScreen from "./pages/auth/LoginScreen";

/* Routes */
import PublicRoute from "./routes/PublicRoute";
import ProtectedRoute from "./routes/ProtectedRoute";

/* Layout */
import { DashboardLayout } from "./layouts/dashboard/index";

const App = () => {
  return (
    <BrowserRouter>
      <Routes>
        {/* Ruta pública */}
        <Route
          path="/login"
          element={
            <PublicRoute redirectPath="/dashboard/analisis">
              <LoginScreen />
            </PublicRoute>
          }
        />

        {/* Ruta protegida */}
        <Route
          path="dashboard/*"
          element={
            <ProtectedRoute>
              <DashboardLayout />
            </ProtectedRoute>
          }
        />

        {/* Redirección inicial */}
        <Route path="/" element={<Navigate to="/dashboard/analisis" replace />} />

        {/* Rutas no encontradas → 404 o redirección */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>

      <ToastContainer
        autoClose={3000}
        draggable={false}
        position="top-right"
        hideProgressBar={false}
        newestOnTop
        closeOnClick
        rtl={false}
        pauseOnHover
      />
    </BrowserRouter>
  );
};

export default App;
