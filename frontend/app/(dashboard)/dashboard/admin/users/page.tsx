"use client";

import { ShieldAlert, Users as UsersIcon } from "lucide-react";
import { useEffect, useState } from "react";
import { toast } from "sonner";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { apiClient } from "@/lib/api-client";
import { extractApiErrorMessage } from "@/lib/auth-actions";
import type { User, UserRole } from "@/types/api";

const ROLE_VARIANT: Record<UserRole, "default" | "secondary" | "outline"> = {
  admin: "default",
  analyst: "secondary",
  editor: "secondary",
  viewer: "outline",
};

export default function AdminUsersPage() {
  const [users, setUsers] = useState<User[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiClient
      .get<{ items: User[]; total: number }>("/users")
      .then((res) => setUsers(res.data.items))
      .catch((err) => {
        const message = extractApiErrorMessage(err, "Could not load users");
        setError(message);
        toast.error(message);
      });
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Users</h1>
        <p className="text-sm text-muted-foreground">Admin-only — manage platform accounts and roles.</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>All users</CardTitle>
        </CardHeader>
        <CardContent>
          {error && (
            <div className="flex flex-col items-center gap-2 py-10 text-center">
              <ShieldAlert className="size-8 text-[var(--status-critical)]" />
              <p className="text-sm font-medium">{error}</p>
              <p className="text-sm text-muted-foreground">
                You may need an administrator account to view this page.
              </p>
            </div>
          )}
          {!error && !users && (
            <div className="space-y-2">
              {Array.from({ length: 4 }).map((_, i) => (
                <Skeleton key={i} className="h-10 w-full" />
              ))}
            </div>
          )}
          {users && users.length === 0 && (
            <div className="flex flex-col items-center gap-2 py-10 text-center text-muted-foreground">
              <UsersIcon className="size-8" />
              <p className="text-sm">No users yet.</p>
            </div>
          )}
          {users && users.length > 0 && (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Name</TableHead>
                  <TableHead>Email</TableHead>
                  <TableHead>Role</TableHead>
                  <TableHead>Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {users.map((user) => (
                  <TableRow key={user.id}>
                    <TableCell className="font-medium">{user.full_name}</TableCell>
                    <TableCell className="text-muted-foreground">{user.email}</TableCell>
                    <TableCell>
                      <Badge variant={ROLE_VARIANT[user.role]} className="capitalize">
                        {user.role}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      {user.is_active ? (
                        <span className="text-[var(--status-good)]">Active</span>
                      ) : (
                        <span className="text-[var(--status-critical)]">Deactivated</span>
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
