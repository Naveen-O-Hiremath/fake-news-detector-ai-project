"use client";

import { ShieldCheck } from "lucide-react";

import { NavLinks } from "@/components/layout/nav-links";

export function DashboardSidebar() {
  return (
    <aside className="hidden w-64 shrink-0 border-r bg-sidebar text-sidebar-foreground md:flex md:flex-col">
      <div className="flex h-14 items-center gap-2 border-b px-4 font-semibold">
        <ShieldCheck className="size-5 text-primary" />
        Fake News Detector
      </div>
      <NavLinks />
    </aside>
  );
}
