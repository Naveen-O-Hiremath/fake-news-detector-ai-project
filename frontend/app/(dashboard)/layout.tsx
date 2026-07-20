"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { DashboardHeader } from "@/components/layout/dashboard-header";
import { DashboardSidebar } from "@/components/layout/dashboard-sidebar";
import { useAuthStore } from "@/lib/auth-store";

/**
 * Client-side route guard. Tokens live in localStorage (via the zustand
 * persist middleware), which a server component / proxy can't read — so
 * gating happens here on mount. Revisit with httpOnly session cookies +
 * `proxy.ts` if/when SSR-protected routes are needed.
 */
export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const accessToken = useAuthStore((state) => state.accessToken);

  useEffect(() => {
    if (!accessToken) {
      router.replace("/login");
    }
  }, [accessToken, router]);

  if (!accessToken) return null;

  return (
    <div className="flex min-h-screen">
      <DashboardSidebar />
      <div className="flex flex-1 flex-col">
        <DashboardHeader />
        <main className="flex-1 space-y-6 p-6">{children}</main>
      </div>
    </div>
  );
}
