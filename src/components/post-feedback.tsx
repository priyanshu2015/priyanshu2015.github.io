"use client";

import { useEffect, useState } from "react";
import { ThumbsDown, ThumbsUp } from "lucide-react";

type Answer = "yes" | "no";

declare global {
  interface Window {
    gtag?: (command: "event", name: string, params: Record<string, string>) => void;
  }
}

/**
 * "Was this helpful?" for an article. The answer goes to GA4 as `article_feedback`
 * and is remembered in this browser, so the same reader isn't counted twice.
 * The thanks stays for three seconds, then the box goes away for good.
 */
export function PostFeedback({ slug }: { slug: string }) {
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [hidden, setHidden] = useState(false);
  const key = `feedback:${slug}`;

  useEffect(() => {
    try {
      const saved = localStorage.getItem(key);
      // Answered on an earlier visit: don't ask, or thank, again.
      setHidden(saved === "yes" || saved === "no");
      setAnswer(null);
    } catch {
      // Storage can be blocked; the buttons still work for this visit.
    }
  }, [key]);

  useEffect(() => {
    if (!answer) return;
    const timer = setTimeout(() => setHidden(true), 3000);
    return () => clearTimeout(timer);
  }, [answer]);

  function vote(value: Answer) {
    setAnswer(value);
    window.gtag?.("event", "article_feedback", { article_slug: slug, helpful: value });
    try {
      localStorage.setItem(key, value);
    } catch {
      // Same as above: nothing to remember it in.
    }
  }

  const button =
    "inline-flex items-center gap-1.5 rounded border px-2.5 py-1.5 text-xs text-muted-foreground transition-colors hover:border-foreground hover:text-foreground";

  if (hidden) return null;

  return (
    <div className="rounded-md border bg-background px-3 py-2.5 shadow-sm xl:shadow-none" aria-live="polite">
      {answer ? (
        <p className="text-xs text-muted-foreground">Thanks for the feedback.</p>
      ) : (
        <div role="group" aria-label="Was this helpful?" className="flex items-center gap-2 xl:flex-wrap">
          <p className="text-xs text-foreground xl:w-full">Was this helpful?</p>
          <button type="button" className={button} onClick={() => vote("yes")}>
            <ThumbsUp className="size-3" aria-hidden />
            Yes
          </button>
          <button type="button" className={button} onClick={() => vote("no")}>
            <ThumbsDown className="size-3" aria-hidden />
            No
          </button>
        </div>
      )}
    </div>
  );
}
