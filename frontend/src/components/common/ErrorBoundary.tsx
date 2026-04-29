import { Component, type ErrorInfo, type ReactNode } from "react";

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
}

interface State {
  hasError: boolean;
  message?: string;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(error: unknown): State {
    return {
      hasError: true,
      message: error instanceof Error ? error.message : "Unexpected error",
    };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("[ErrorBoundary]", error, info);
  }

  reset = () => this.setState({ hasError: false, message: undefined });

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) return this.props.fallback;
      return (
        <div className="flex min-h-[40vh] flex-col items-center justify-center p-6 text-center">
          <h2>Something went wrong</h2>
          <p className="mt-2 max-w-md text-ws-dark-600">
            {this.state.message ??
              "The page hit an unexpected error. Try refreshing or returning to the dashboard."}
          </p>
          <button
            type="button"
            className="btn btn-primary mt-4"
            onClick={() => {
              this.reset();
              window.location.assign("/");
            }}
          >
            Reload
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}
