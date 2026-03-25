"use client";

import { useState } from "react";

export default function SettingsPage() {
  const [threshold, setThreshold] = useState("0.72");
  const [template, setTemplate] = useState(
    "Анализируй разговор и верни строго JSON. Все рекомендации и пояснения только на русском языке.",
  );

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Настройки</h1>
      <div className="card space-y-3 p-4">
        <h2 className="text-lg font-semibold">Параметры анализа</h2>
        <label className="block text-sm">
          Порог confidence для ручной проверки
          <input
            className="mt-1 w-full rounded-xl border border-line px-3 py-2"
            value={threshold}
            onChange={(e) => setThreshold(e.target.value)}
          />
        </label>
        <label className="block text-sm">
          Шаблон prompt (русский)
          <textarea
            className="mt-1 h-40 w-full rounded-xl border border-line px-3 py-2"
            value={template}
            onChange={(e) => setTemplate(e.target.value)}
          />
        </label>
        <button className="rounded-xl bg-accent px-4 py-2 text-white">Сохранить настройки</button>
        <p className="text-xs text-slate-500">Demo implementation: сохранение пока локальное на клиенте.</p>
      </div>
    </div>
  );
}
