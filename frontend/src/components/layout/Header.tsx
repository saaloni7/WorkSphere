import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Bell,
  ChevronDown,
  LogOut,
  Menu,
  Settings,
  User as UserIcon,
} from "lucide-react";

import { Avatar } from "@/components/common/Avatar";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { selectProject } from "@/store/slices/projectSlice";
import { logout } from "@/store/slices/authSlice";
import { toggleSidebar } from "@/store/slices/uiSlice";
import { APP_NAME } from "@/utils/constants";
import { cn } from "@/utils/helpers";

export function Header() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const user = useAppSelector((state) => state.auth.user);
  const projects = useAppSelector((state) => state.project.items);
  const selectedId = useAppSelector((state) => state.project.selectedId);
  const [projectMenuOpen, setProjectMenuOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const projectRef = useRef<HTMLDivElement>(null);
  const userRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (projectRef.current && !projectRef.current.contains(e.target as Node)) {
        setProjectMenuOpen(false);
      }
      if (userRef.current && !userRef.current.contains(e.target as Node)) {
        setUserMenuOpen(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const selected = projects.find((p) => p.id === selectedId);

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-4 border-b border-ws-dark-300 bg-ws-dark-100 px-4 sm:px-6">
      <div className="flex items-center gap-3">
        <button
          className="btn-icon lg:hidden"
          aria-label="Toggle sidebar"
          onClick={() => dispatch(toggleSidebar())}
        >
          <Menu size={20} />
        </button>
        <button
          onClick={() => navigate("/")}
          className="flex items-center gap-2 font-heading text-lg font-bold text-ws-dark-800"
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-md bg-ws-primary-400 text-white shadow-sm">
            <svg viewBox="0 0 32 32" className="h-5 w-5" aria-hidden>
              <path
                d="M9 22 L13 10 L16 18 L19 10 L23 22"
                stroke="currentColor"
                strokeWidth="2.4"
                fill="none"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          </span>
          <span className="hidden sm:inline">{APP_NAME}</span>
        </button>
      </div>

      <div className="hidden flex-1 justify-center md:flex">
        <div ref={projectRef} className="relative">
          <button
            className="flex items-center gap-2 rounded-md border border-ws-dark-300 bg-ws-dark-50 px-3 py-2 text-sm text-ws-dark-800 hover:bg-ws-dark-200 transition-colors"
            onClick={() => setProjectMenuOpen((v) => !v)}
          >
            <span className="text-ws-dark-600 text-xs uppercase tracking-wide">
              Project
            </span>
            <span className="font-medium">
              {selected?.name ?? "No project"}
            </span>
            <ChevronDown size={16} className="text-ws-dark-600" />
          </button>
          {projectMenuOpen && (
            <ul className="ws-fade-in absolute left-1/2 mt-2 w-72 -translate-x-1/2 rounded-md border border-ws-dark-300 bg-ws-dark-100 py-2 shadow-lg">
              {projects.length === 0 && (
                <li className="px-3 py-2 text-sm text-ws-dark-600">
                  No projects available
                </li>
              )}
              {projects.map((project) => (
                <li key={project.id}>
                  <button
                    onClick={() => {
                      dispatch(selectProject(project.id));
                      setProjectMenuOpen(false);
                    }}
                    className={cn(
                      "flex w-full items-center justify-between px-3 py-2 text-sm transition-colors hover:bg-ws-dark-200",
                      project.id === selectedId
                        ? "text-ws-primary-400"
                        : "text-ws-dark-800",
                    )}
                  >
                    <span className="text-truncate max-w-[180px]">{project.name}</span>
                    <span className="text-xs uppercase text-ws-dark-600">
                      {project.status.replace("_", " ")}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <div className="flex items-center gap-2">
        <button className="btn-icon relative" aria-label="Notifications">
          <Bell size={18} />
          <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-ws-danger-500 pulse-soft" />
        </button>
        <div ref={userRef} className="relative">
          <button
            className="flex items-center gap-2 rounded-md px-2 py-1.5 hover:bg-ws-dark-200 transition-colors"
            onClick={() => setUserMenuOpen((v) => !v)}
          >
            <Avatar
              name={user?.full_name ?? "User"}
              src={user?.avatar_url}
              size={32}
            />
            <div className="hidden text-left sm:block">
              <p className="text-sm font-semibold text-ws-dark-800 leading-tight">
                {user?.full_name ?? "User"}
              </p>
              <p className="text-xs text-ws-dark-600 leading-tight">
                {user?.role}
              </p>
            </div>
            <ChevronDown size={14} className="text-ws-dark-600" />
          </button>
          {userMenuOpen && (
            <ul className="ws-fade-in absolute right-0 mt-2 w-56 rounded-md border border-ws-dark-300 bg-ws-dark-100 py-2 shadow-lg">
              <li>
                <button className="flex w-full items-center gap-2 px-3 py-2 text-sm text-ws-dark-800 hover:bg-ws-dark-200">
                  <UserIcon size={16} /> Profile
                </button>
              </li>
              <li>
                <button className="flex w-full items-center gap-2 px-3 py-2 text-sm text-ws-dark-800 hover:bg-ws-dark-200">
                  <Settings size={16} /> Settings
                </button>
              </li>
              <li className="my-1 border-t border-ws-dark-300" />
              <li>
                <button
                  onClick={() => {
                    dispatch(logout());
                    navigate("/login");
                  }}
                  className="flex w-full items-center gap-2 px-3 py-2 text-sm text-ws-danger-500 hover:bg-ws-dark-200"
                >
                  <LogOut size={16} /> Sign out
                </button>
              </li>
            </ul>
          )}
        </div>
      </div>
    </header>
  );
}
