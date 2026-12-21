import React from "react";

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, message: "" };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error.message || "An unexpected UI error occurred." };
  }

  componentDidCatch(error: Error) {
    console.error("Nexora Brain UI ErrorBoundary:", error);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{ maxWidth: 520, margin: "5rem auto", padding: "1.5rem", textAlign: "center" }}>
          <div className="card">
            <h2 style={{ marginTop: 0 }}>Something went wrong</h2>
            <p style={{ color: "var(--muted)" }}>{this.state.message}</p>
            <button className="btn btn-primary" onClick={() => window.location.reload()}>
              Reload Page
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
