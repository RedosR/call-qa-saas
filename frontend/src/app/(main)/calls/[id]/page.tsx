"use client";

import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";

import { apiFetch } from "@/lib/api/client";

type Transcript = {
  call_id: string;
  full_text: string;
  segments: { start_sec: number; end_sec: number; speaker_role: string; speaker_label: string; text: string }[];
};

type Analysis = {
  analysis_id: string;
  manager_name: string;
  overall_score: number;
  summary: string;
  strengths: string[];
  weaknesses: string[];
  missed_opportunities: string[];
  bad_phrases: string[];
  replacement_phrases: string[];
  key_questions_to_ask: string[];
  criteria_scores: {
    criterion_code: string;
    criterion_name: string;
    score: number;
    reason: string;
    evidence: string[];
    recommendation: string;
    better_phrase: string;
    confidence: number;
    manual_review_required: boolean;
  }[];
};

export default function CallDetailsPage() {
  const params = useParams<{ id: string }>();
  const callId = params.id;

  const call = useQuery({ queryKey: ["call", callId], queryFn: () => apiFetch(`/calls/${callId}`) });
  const transcript = useQuery({ queryKey: ["transcript", callId], queryFn: () => apiFetch<Transcript>(`/transcripts/${callId}`) });
  const analysis = useQuery({ queryKey: ["analysis", callId], queryFn: () => apiFetch<Analysis>(`/analysis/${callId}`) });
  const similarCases = useQuery({ queryKey: ["similar-cases", callId], queryFn: () => apiFetch<{ case_id: string; reason: string }[]>(`/analysis/${analysis.data?.analysis_id || ""}/similar-cases`), enabled: !!analysis.data?.analysis_id });

  if (call.isLoading) return <div className="card p-6">Загрузка деталей звонка...</div>;
  if (call.isError) return <div className="card p-6 text-danger">Ошибка загрузки звонка.</div>;

  return (
    <div className="space-y-5">
      <div className="card p-4">
        <h1 className="text-2xl font-semibold">Детали звонка</h1>
        <p className="mt-1 text-sm text-slate-600">
          Менеджер: <span className="font-medium">{(call.data as any).manager}</span>
        </p>
        <p className="text-sm text-slate-600">Статус: {(call.data as any).status_label}</p>
        <p className="text-sm text-slate-600">Итоговая оценка: {(call.data as any).overall_score || "—"}</p>
        <div className="mt-3 rounded-xl border border-line p-3">
          <p className="mb-2 text-sm font-medium">Аудиоплеер</p>
          <audio controls className="w-full">
            <source src="" />
          </audio>
          <p className="mt-2 text-xs text-slate-500">Demo implementation: waveform заменён базовым плеером.</p>
        </div>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <section className="card p-4">
          <h2 className="mb-3 text-lg font-semibold">Расшифровка с ролями</h2>
          {transcript.isLoading && <p>Загрузка расшифровки...</p>}
          {transcript.data?.segments.map((s, idx) => (
            <div key={idx} className="mb-2 rounded-xl border border-line p-2">
              <div className="mb-1 text-xs text-slate-500">
                {s.speaker_label} [{s.start_sec.toFixed(1)}-{s.end_sec.toFixed(1)}]
              </div>
              <div>{s.text}</div>
            </div>
          ))}
        </section>

        <section className="card p-4">
          <h2 className="mb-3 text-lg font-semibold">Итоги анализа</h2>
          {analysis.isLoading && <p>Загрузка анализа...</p>}
          {analysis.data && (
            <div className="space-y-3">
              <p className="text-sm">Итоговый score: <span className="font-semibold">{analysis.data.overall_score}/10</span></p>
              <p className="text-sm">{analysis.data.summary}</p>
              <div>
                <p className="font-medium">Что менеджер упустил</p>
                <ul className="list-disc pl-5 text-sm">
                  {analysis.data.missed_opportunities.map((item, i) => (
                    <li key={i}>{item}</li>
                  ))}
                </ul>
              </div>
              <div>
                <p className="font-medium">Плохие фразы и замены</p>
                <ul className="list-disc pl-5 text-sm">
                  {analysis.data.bad_phrases.map((item, i) => (
                    <li key={i}>{item} → {analysis.data.replacement_phrases[i] || "—"}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </section>
      </div>

      <section className="card p-4">
        <h2 className="mb-3 text-lg font-semibold">Оценки по критериям</h2>
        <div className="grid gap-3 md:grid-cols-2">
          {analysis.data?.criteria_scores.map((item) => (
            <div key={item.criterion_code} className="rounded-xl border border-line p-3">
              <div className="flex items-center justify-between">
                <p className="font-medium">{item.criterion_name}</p>
                <span className="rounded-lg bg-accent/10 px-2 py-1 text-accent">{item.score}/10</span>
              </div>
              <p className="mt-2 text-sm">{item.reason}</p>
              <details className="mt-2 text-sm">
                <summary className="cursor-pointer">Показать evidence</summary>
                <ul className="mt-1 list-disc pl-5">
                  {item.evidence.map((ev, i) => <li key={i}>{ev}</li>)}
                </ul>
              </details>
              <p className="mt-2 text-sm">Рекомендация: {item.recommendation}</p>
              <p className="text-sm">Лучшая формулировка: {item.better_phrase}</p>
              <p className="text-xs text-slate-500">Confidence: {(item.confidence * 100).toFixed(0)}%</p>
            </div>
          ))}
        </div>
      </section>

      <section className="card p-4">
        <h2 className="mb-3 text-lg font-semibold">Использованные похожие кейсы</h2>
        {similarCases.isLoading && <p>Загрузка...</p>}
        {similarCases.data?.length ? (
          <ul className="space-y-2">
            {similarCases.data.map((c) => (
              <li key={c.case_id} className="rounded-xl border border-line p-2 text-sm">{c.reason}</li>
            ))}
          </ul>
        ) : (
          <p className="text-sm text-slate-600">Похожие кейсы не использовались.</p>
        )}
      </section>
    </div>
  );
}
