"use client";

import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { apiFetch } from "@/lib/api/client";
import { SummaryStats, TrendPoint } from "@/lib/types";

export default function DashboardPage() {
  const summary = useQuery({
    queryKey: ["summary"],
    queryFn: () => apiFetch<SummaryStats>("/dashboard/summary"),
  });
  const weak = useQuery({
    queryKey: ["weak-spots"],
    queryFn: () => apiFetch<{ criterion_name: string; average_score: number }[]>("/dashboard/weak-spots"),
  });
  const leaderboard = useQuery({
    queryKey: ["leaderboard"],
    queryFn: () => apiFetch<{ manager_name: string; average_score: number; total_calls: number }[]>("/dashboard/leaderboard"),
  });
  const trends = useQuery({
    queryKey: ["trends"],
    queryFn: () => apiFetch<TrendPoint[]>("/dashboard/trends"),
  });

  if (summary.isLoading) return <div className="card p-6">Загрузка дашборда...</div>;
  if (summary.isError) return <div className="card p-6 text-danger">Ошибка загрузки дашборда.</div>;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Дашборд</h1>
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard title="Обработано звонков" value={summary.data.processed_calls.toString()} />
        <KpiCard title="Ожидают обработки" value={summary.data.queued_calls.toString()} />
        <KpiCard title="Средняя оценка" value={`${summary.data.average_score}/10`} />
        <KpiCard title="Нужна ручная проверка" value={`${summary.data.manual_review_percent}%`} />
      </section>
      <section className="grid gap-4 lg:grid-cols-2">
        <div className="card p-4">
          <h2 className="mb-3 text-lg font-semibold">Динамика по месяцам</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={trends.data || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="period" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="average_score" fill="#0f766e" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card p-4">
          <h2 className="mb-3 text-lg font-semibold">Топ слабых критериев</h2>
          <div className="space-y-3">
            {(weak.data || []).map((item) => (
              <div key={item.criterion_name} className="flex items-center justify-between rounded-xl border border-line px-3 py-2">
                <span>{item.criterion_name}</span>
                <span className="rounded-lg bg-warning/10 px-2 py-1 text-warning">{item.average_score}/10</span>
              </div>
            ))}
          </div>
        </div>
      </section>
      <section className="card p-4">
        <h2 className="mb-3 text-lg font-semibold">Рейтинг менеджеров</h2>
        <div className="space-y-2">
          {(leaderboard.data || []).map((item, index) => (
            <div key={item.manager_name} className="flex items-center justify-between rounded-xl border border-line px-3 py-2">
              <div className="flex items-center gap-3">
                <span className="w-7 rounded-lg bg-slate-100 py-1 text-center text-sm">{index + 1}</span>
                <span>{item.manager_name}</span>
              </div>
              <span>{item.average_score}/10</span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function KpiCard({ title, value }: { title: string; value: string }) {
  return (
    <div className="card p-4">
      <p className="text-sm text-slate-600">{title}</p>
      <p className="mt-2 text-3xl font-semibold">{value}</p>
    </div>
  );
}
