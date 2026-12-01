import { Route, Routes } from "react-router-dom";

import AppLayout from "./components/AppLayout";
import Configuracion from "./pages/Configuracion";
import Borradores from "./pages/Borradores";
import Dashboard from "./pages/Dashboard";
import DetalleEvaluacion from "./pages/DetalleEvaluacion";
import Galeria from "./pages/Galeria";
import Historial from "./pages/Historial";
import NuevaEvaluacion from "./pages/NuevaEvaluacion";
import Reportes from "./pages/Reportes";

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/nueva-evaluacion" element={<NuevaEvaluacion />} />
        <Route path="/galeria" element={<Galeria />} />
        <Route path="/borradores" element={<Borradores />} />
        <Route path="/historial" element={<Historial />} />
        <Route path="/historial/:id" element={<DetalleEvaluacion />} />
        <Route path="/reportes" element={<Reportes />} />
        <Route path="/configuracion" element={<Configuracion />} />
      </Route>
    </Routes>
  );
}