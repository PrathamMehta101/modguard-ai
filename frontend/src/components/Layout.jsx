import { BarChart3, LayoutDashboard, ShieldAlert } from 'lucide-react'
import { NavLink } from 'react-router-dom'

const navItems = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/moderation', label: 'Moderation', icon: ShieldAlert },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
]

export default function Layout({ children }) {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col md:flex-row">
      <aside className="w-full md:w-64 border-b md:border-b-0 md:border-r border-slate-800 bg-slate-900/70 p-4 flex flex-col">
        <div className="px-2 py-3">
          <h1 className="text-lg font-bold tracking-tight text-white">ModGuard AI</h1>
          <p className="text-xs text-slate-400">YouTube Comment Moderation</p>
        </div>

        <nav className="mt-4 flex md:flex-col gap-1 overflow-x-auto">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-indigo-600 text-white'
                    : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="mt-auto hidden md:block pt-6 px-2 text-xs text-slate-500">
          Channel: <span className="text-slate-300">@sundaskhalid</span>
        </div>
      </aside>

      <main className="flex-1 p-6 md:p-8 overflow-y-auto">{children}</main>
    </div>
  )
}
