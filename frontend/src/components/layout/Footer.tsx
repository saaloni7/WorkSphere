import { APP_NAME } from "@/utils/constants";

export function Footer() {
  return (
    <footer className="border-t border-ws-dark-300 bg-ws-dark-100 px-4 py-3 text-xs text-ws-dark-600 sm:px-6">
      <div className="flex flex-col items-start justify-between gap-1 sm:flex-row sm:items-center">
        <span>
          © {new Date().getFullYear()} {APP_NAME}. All rights reserved.
        </span>
        <span className="text-ws-dark-500">
          Engineering productivity, made measurable.
        </span>
      </div>
    </footer>
  );
}
