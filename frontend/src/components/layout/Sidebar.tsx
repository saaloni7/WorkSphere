import { NavLink } from "react-router-dom";
import {
  Activity,
  BarChart3,
  GitBranch,
  KanbanSquare,
  LayoutDashboard,
  TrendingUp,
  Users,
  X,
} from "lucide-react";

import { Avatar } from "@/components/common/Avatar";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { toggleSidebar } from "@/store/slices/uiSlice";
import { cn } from "@/utils/helpers";

const NAV = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/team", label: "Team Performance", icon: Users },
  { to: "/tasks", label: "Task Board", icon: KanbanSquare },
  { to: "/git", label: "Git Activity", icon: GitBranch },
  { to: "/progress", label: "Project Progress", icon: TrendingUp },
  { to: "/analytics", label: "Analytics", icon: BarChart3 },
];

export function Sidebar() {
  const dispatch = useAppDispatch();
  const open = useAppSelector((state) => state.ui.sidebarOpen);
  const user = useAppSelector((state) => state.auth.user);

  return (
    <>
      <aside className="hidden h-[calc(100vh-64px)] w-[220px] flex-col border-r border-ws-dark-300 bg-ws-dark-100 lg:flex">
        <SidebarContents />
        {user && (
          <div className="mt-auto flex items-center gap-3 border-t border-ws-dark-300 p-4">
            <Avatar name={user.full_name} src={user.avatar_url} size={36} />
            <div className="flex-1 min-w-0">
              <p className="text-sm font-semibold text-ws-dark-800 text-truncate">
                {user.full_name}
              </p>
              <p className="text-xs text-ws-dark-600 text-truncate">{user.email}</p>
            </div>
          </div>
        )}
      </aside>

      {open && (
        <div
          className="fixed inset-0 z-40 flex lg:hidden"
          role="dialog"
          aria-modal="true"
        >
          <div
            className="absolute inset-0 bg-black/60 backdrop-blur-sm ws-fade-in"
            onClick={() => dispatch(toggleSidebar(false))}
          />
          <aside className="ws-slide-up relative z-50 flex h-full w-64 flex-col border-r border-ws-dark-300 bg-ws-dark-100">
            <div className="flex items-center justify-between p-4">
              <span className="font-heading text-lg font-bold">Navigation</span>
              <button
                className="btn-icon"
                aria-label="Close sidebar"
                onClick={() => dispatch(toggleSidebar(false))}
              >
                <X size={18} />
              </button>
            </div>
            <SidebarContents onNavigate={() => dispatch(toggleSidebar(false))} />
          </aside>
        </div>
      )}
    </>
  );
}

function SidebarContents({ onNavigate }: { onNavigate?: () => void }) {
  return (
    <nav className="flex flex-1 flex-col gap-1 px-3 py-4">
      {NAV.map(({ to, label, icon: Icon }) => (
        <NavLink
          key={to}
          to={to}
          end={to === "/"}
          onClick={onNavigate}
          className={({ isActive }) =>
            cn(
              "group relative flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors",
              isActive
                ? "bg-ws-dark-200 font-semibold text-ws-dark-800"
                : "text-ws-dark-700 hover:bg-ws-dark-200",
            )
          }
        >
          {({ isActive }) => (
            <>
              {isActive && (
                <span
                  aria-hidden
                  className="absolute left-0 top-1.5 bottom-1.5 w-1 rounded-r-md bg-ws-primary-400"
                />
              )}
              <Icon size={18} className="text-ws-dark-700" />
              <span>{label}</span>
            </>
          )}
        </NavLink>
      ))}
      <div className="mt-6 px-3 text-xs uppercase tracking-wide text-ws-dark-500">
        Status
      </div>
      <div className="mt-2 flex items-center gap-2 px-3 text-xs text-ws-dark-600">
        <Activity size={14} className="text-ws-success-500" /> All systems
        operational
      </div>
    </nav>
  );
}
