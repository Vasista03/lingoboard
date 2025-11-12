/** Root component managing layout and routing. */
import { NavLink, Route, Routes } from "react-router-dom";
import { BarChart3, HomeIcon, Languages, Settings as SettingsIcon } from "lucide-react";
import Home from "./pages/Home";
import LanguagesPage from "./pages/Languages";
import AnalyticsPage from "./pages/Analytics";
import SettingsPage from "./pages/Settings";

const tabs = [
  { to: "/", label: "Home", icon: HomeIcon },
  { to: "/languages", label: "Languages", icon: Languages },
  { to: "/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/settings", label: "Settings", icon: SettingsIcon }
];

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-purple-950 text-slate-100">
      <header className="border-b border-white/10 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-6xl mx-auto flex items-center justify-between py-4 px-6">
          <span className="font-semibold tracking-wide text-lg">LingoType Keyboard</span>
          <nav className="flex gap-4 text-sm uppercase tracking-wider">
            {tabs.map(tab => (
              <NavLink
                key={tab.to}
                to={tab.to}
                className={({ isActive }) =>
                  `flex items-center gap-1 px-3 py-2 rounded-full transition ${
                    isActive ? "bg-brand text-white" : "text-white/70 hover:text-white"
                  }`
                }
              >
                <tab.icon size={16} />
                {tab.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>
      <main className="max-w-6xl mx-auto px-6 py-8">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/languages" element={<LanguagesPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Routes>
      </main>
    </div>
  );
}
