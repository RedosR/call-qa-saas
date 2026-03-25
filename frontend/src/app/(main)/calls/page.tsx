"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api/client";
import { CallItem } from "@/lib/types";

export default function CallsPage() {
  const [status, setStatus] = useState("all");
  const [problemOnly, setProblemOnly] = useState(false);
  const [manualOnly, setManualOnly] = useState(false);

  const { data, isLoading, isError } = useQuery({
    queryKey: ["calls"],
    queryFn: () => apiFetch<CallItem[]>("/calls"),
  });

  const filtered = useMemo(() => {
    return (data || []).filter((c) => {
      if (status !== "all" && c.status !== status) return false;
      if (problemOnly && (c.overall_score ?? 0) >= 6.5) return false;
      if (manualOnly && !c.needs_manual_review) return false;
      return true;
    });
  }, [data, status, problemOnly, manualOnly]);

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Звонки</h1>
      <div className="card grid gap-3 p-4 md:grid-cols-4">
        <select className="rounded-xl border border-line px-3 py-2" value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="all">Все статусы</option>
          <option value="queued">В очереди</option>
          <option value="transcribing">Расшифровка</option>
          <option value="analyzing">Анализ</option>
          <option value="completed">Завершён</option>
          <option value="failed">Ошибка</option>
        </select>
        <label className="flex items-center gap-2">
          <input type="checkbox" checked={problemOnly} onChange={(e) => setProblemOnly(e.target.checked)} />
          Только проблемные звонки
        </label>
        <label className="flex items-center gap-2">
          <input type="checkbox" checked={manualOnly} onChange={(e) => setManualOnly(e.target.checked)} />
          Только с ручной правкой
        </label>
        <div className="text-sm text-slate-600">Найдено: {filtered.length}</div>
      </div>
      {isLoading && <div className="card p-4">Загрузка списка звонков...</div>}
      {isError && <div className="card p-4 text-danger">Ошибка загрузки списка звонков.</div>}
      {!isLoading && !isError && filtered.length === 0 && <div className="card p-4">По выбранным фильтрам звонков не найдено.</div>}
      {!isLoading && !isError && filtered.length > 0 && (
        <div className="card overflow-auto">
          <table className="min-w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="px-3 py-2">Дата</th>
                <th className="px-3 py-2">Менеджер</th>
                <th className="px-3 py-2">Длительность</th>
                <th className="px-3 py-2">Статус</th>
                <th className="px-3 py-2">Итоговая оценка</th>
                <th className="px-3 py-2">Ручная проверка</th>
                <th className="px-3 py-2">Теги</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((call) => (
                <tr key={call.id} className="border-t border-line hover:bg-slate-50">
                  <td className="px-3 py-2">
                    <Link className="text-accent underline-offset-2 hover:underline" href={`/calls/${call.id}`}>
                      {new Date(call.date).toLocaleString("ru-RU")}
                    </Link>
                  </td>
                  <td className="px-3 py-2">{call.manager}</td>
                  <td className="px-3 py-2">{Math.floor(call.duration / 60)} мин</td>
                  <td className="px-3 py-2">{call.status_label}</td>
                  <td className="px-3 py-2">{call.overall_score ? `${call.overall_score}/10` : "—"}</td>
                  <td className="px-3 py-2">{call.needs_manual_review ? "Да" : "Нет"}</td>
                  <td className="px-3 py-2">{call.tags.join(", ") || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
