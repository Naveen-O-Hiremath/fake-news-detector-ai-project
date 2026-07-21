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
  const hasHydrated = useAuthStore((state) => state.hasHydrated);

  useEffect(() => {
    // Wait for the persisted token to be read back from localStorage first
    // — on a hard reload this effect runs before hydration finishes, and
    // accessToken is momentarily null even for an already-logged-in user.
    if (hasHydrated && !accessToken) {
      router.replace("/login");
    }
  }, [hasHydrated, accessToken, router]);

  if (!hasHydrated || !accessToken) return null;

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
