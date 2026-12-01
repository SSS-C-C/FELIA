import { NavLink, Outlet } from "react-router-dom";

const NAV_ITEMS = [
  { to: "/", label: "Dashboard" },
  { to: "/nueva-evaluacion", label: "Nueva evaluación" },
  { to: "/galeria", label: "Galería" },
  { to: "/borradores", label: "Mis borradores" },
  { to: "/historial", label: "Historial" },
  { to: "/reportes", label: "Reportes" },
  { to: "/configuracion", label: "Configuración" },
];

export default function AppLayout() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="app-header__brand">
          <span className="app-header__title"><span className="felia-mark" aria-hidden="true">◉</span>FELIA</span>
          <span className="app-header__subtitle">
            Sistema de evaluación de fluorescencia residual
          </span>
        </div>
      </header>
      <div className="app-body">
        <nav className="app-nav" aria-label="Navegación principal">
          <ul className="app-nav__list">
            {NAV_ITEMS.map((item) => (
              <li key={item.to}>
                <NavLink
                  to={item.to}
                  end={item.to === "/"}
                  className={({ isActive }) =>
                    isActive ? "app-nav__link app-nav__link--active" : "app-nav__link"
                  }
                >
                  {item.label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
        <main className="app-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}