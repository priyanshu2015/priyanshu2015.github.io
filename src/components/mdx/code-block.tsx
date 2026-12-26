"use client";

import { useRef, useState } from "react";
import { Check, Copy, TriangleAlert } from "lucide-react";

/**
 * A code block with a copy button.
 *
 * The <pre> itself is still Shiki's build-time output — this only wraps it and reads
 * the rendered text back out of the DOM on click. That's deliberate: passing the raw
 * source down as a prop would ship every snippet to the browser twice, once as
 * highlighted markup and once as a plain string, on a page where the code is most of
 * the payload.
 */
export function CodeBlock({ children, ...props }: React.ComponentProps<"pre">) {
  const ref = useRef<HTMLPreElement>(null);
  const [status, setStatus] = useState<"idle" | "copied" | "error">("idle");

  async function copy() {
    const text = ref.current?.innerText ?? "";
    if (!text) return;

    try {
      await navigator.clipboard.writeText(text);
      setStatus("copied");
      setTimeout(() => setStatus("idle"), 2000);
    } catch {
      setStatus("error");
      setTimeout(() => setStatus("idle"), 3000);
    }
  }

  return (
    <div className="group relative">
      <pre ref={ref} {...props}>
        {children}
      </pre>
      <button
        type="button"
        onClick={copy}
        aria-label={status === "copied" ? "Copied" : status === "error" ? "Copy failed. Select code to copy" : "Copy code"}
        className="absolute right-2 top-2 inline-flex items-center gap-1.5 rounded-md border bg-background px-2 py-1.5 text-xs text-muted-foreground shadow-sm transition-colors hover:text-foreground"
      >
        {status === "copied" ? (
          <Check className="size-3.5 text-green-600 dark:text-green-400" aria-hidden />
        ) : status === "error" ? (
          <TriangleAlert className="size-3.5 text-red-600 dark:text-red-400" aria-hidden />
        ) : (
          <Copy className="size-3.5" aria-hidden />
        )}
        <span className="sr-only sm:not-sr-only" aria-live="polite">{status === "copied" ? "Copied" : status === "error" ? "Select to copy" : "Copy"}</span>
      </button>
    </div>
  );
}
