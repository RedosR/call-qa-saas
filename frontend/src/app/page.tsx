import Link from "next/link";

export default function Page() {
  return (
    <div className="flex min-h-screen items-center justify-center">
      <div className="card p-8 text-center">
        <h1 className="text-2xl font-semibold">Контроль качества звонков</h1>
        <p className="mt-2 text-sm text-slate-600">Откройте рабочий интерфейс системы.</p>
        <Link href="/login" className="mt-6 inline-block rounded-xl bg-accent px-5 py-2 text-white">
          Перейти ко входу
        </Link>
      </div>
    </div>
  );
}
