"use client";

import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "@/lib/api/client";

type KbCase = {
  id: string;
  title: string;
  situation: string;
  bad_example: string;
  good_example: string;
  recommendation: string;
  is_active: boolean;
};

export default function KnowledgeBasePage() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["knowledge-base"],
    queryFn: () => apiFetch<KbCase[]>("/knowledge-base"),
  });

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">База знаний</h1>
      <p className="text-sm text-slate-600">Подтверждённые кейсы из ручных проверок, используемые в следующих анализах.</p>
      {isLoading && <div className="card p-4">Загрузка базы знаний...</div>}
      {isError && <div className="card p-4 text-danger">Ошибка загрузки базы знаний.</div>}
      {!!data?.length && (
        <div className="space-y-3">
          {data.map((c) => (
            <article key={c.id} className="card p-4">
              <div className="mb-2 flex items-center justify-between">
                <h2 className="font-semibold">{c.title}</h2>
                <span className={`rounded-lg px-2 py-1 text-xs ${c.is_active ? "bg-accent/10 text-accent" : "bg-slate-100 text-slate-600"}`}>
                  {c.is_active ? "Активен" : "Отключён"}
                </span>
              </div>
              <p className="text-sm"><b>Ситуация:</b> {c.situation}</p>
              <p className="mt-1 text-sm"><b>Неудачный пример:</b> {c.bad_example}</p>
              <p className="mt-1 text-sm"><b>Лучший пример:</b> {c.good_example}</p>
              <p className="mt-1 text-sm"><b>Рекомендация:</b> {c.recommendation}</p>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
