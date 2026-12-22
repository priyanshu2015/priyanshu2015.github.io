"use client";

import { useEffect } from "react";

export function MovedPage({ to, title }: { to: string; title: string }) {
  useEffect(() => {
    window.location.replace(`${to}${window.location.search}${window.location.hash}`);
  }, [to]);

  return (
    <div>
      <h1 className="text-3xl font-semibold tracking-tight">{title}</h1>
      <p className="mt-3 text-muted-foreground">
        This page has moved. <a href={to} className="text-link underline underline-offset-4">Continue to {title}</a>.
      </p>
    </div>
  );
}
