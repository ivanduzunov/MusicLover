import type { PropsWithChildren } from "react";
import { NavBar } from "./NavBar";

export function Layout({ children }: PropsWithChildren) {
  return (
    <div className="app-shell">
      <NavBar />
      <main className="page-content">{children}</main>
    </div>
  );
}
