"use client";

import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api/client";

export default function ManagersPage() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["managers"],
    queryFn: () => apiFetch<{ id: string; full_name: string; position: string; team: string }[]>("/managers"),
  });

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Менеджеры</h1>
      {isLoading && <div className="card p-4">Загрузка списка менеджеров...</div>}
      {isError && <div className="card p-4 text-danger">Ошибка загрузки менеджеров.</div>}
      {!!data?.length && (
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {data.map((m) => (
            <div key={m.id} className="card p-4">
              <h2 className="font-semibold">{m.full_name}</h2>
              <p className="text-sm text-slate-600">{m.position}</p>
              <p className="text-sm text-slate-600">Команда: {m.team || "—"}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
