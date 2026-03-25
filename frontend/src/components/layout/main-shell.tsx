"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const menu = [
  { href: "/dashboard", label: "Дашборд" },
  { href: "/calls", label: "Звонки" },
  { href: "/managers", label: "Менеджеры" },
  { href: "/knowledge-base", label: "База знаний" },
  { href: "/settings", label: "Настройки" },
];

export function MainShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  return (
    <div className="min-h-screen">
      <div className="mx-auto flex max-w-7xl gap-6 px-4 py-6 md:px-6">
        <aside className="card sticky top-6 hidden h-[calc(100vh-3rem)] w-64 p-4 md:block">
          <h1 className="mb-6 text-lg font-semibold">Контроль качества звонков</h1>
          <nav className="space-y-2">
            {menu.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className={`block rounded-xl px-3 py-2 text-sm ${
                  pathname.startsWith(item.href)
                    ? "bg-accent text-white"
                    : "text-ink/80 hover:bg-slate-100"
                }`}
              >
                {item.label}
              </Link>
            ))}
          </nav>
        </aside>
        <main className="w-full">{children}</main>
      </div>
    </div>
  );
}
