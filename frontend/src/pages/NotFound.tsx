import { Link } from "react-router-dom";

import { Button } from "@/components/common/Button";

export function NotFoundPage() {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center text-center">
      <p className="font-heading text-3xl text-ws-primary-400">404</p>
      <h1 className="mt-2">Page not found</h1>
      <p className="mt-2 max-w-md text-sm text-ws-dark-600">
        We couldn't find what you're looking for. Try heading back to the dashboard.
      </p>
      <Link to="/" className="mt-4 inline-block">
        <Button variant="primary">Go to dashboard</Button>
      </Link>
    </div>
  );
}
