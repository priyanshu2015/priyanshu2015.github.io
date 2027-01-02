import { DATA } from "@/data/resume";

/** One line pointing research readers to the Instagram account. */
export function InstagramNote({ className }: { className?: string }) {
  const instagram = DATA.contact.social.find((s) => s.icon === "instagram");
  if (!instagram) return null;

  return (
    <p className={className}>
      I post bite-sized market research and stock analysis regularly on Instagram:{" "}
      <a
        href={instagram.url}
        target="_blank"
        rel="noopener noreferrer"
        className="text-link underline underline-offset-2"
      >
        @transparent.detailed
      </a>
    </p>
  );
}
