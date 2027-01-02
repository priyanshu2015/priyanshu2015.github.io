import type { Metadata } from "next";
import Link from "next/link";
import { formatDate, getResearchPosts } from "@/lib/posts";
import { getAllSkills } from "@/lib/skills";
import { FinancePostList } from "@/components/finance-post-list";
import { SkillDownload } from "@/components/skill-download";
import { InstagramNote } from "@/components/instagram-note";
import { breadcrumbJsonLd, collectionJsonLd, serializeJsonLd } from "@/lib/json-ld";
import { DATA } from "@/data/resume";

const description = "Research on Indian stocks, valuation, and macro trends, plus practical investing guides and a downloadable AI skill for stock analysis."
const seoTitle = "Stock Analysis & Investing Research";
const image = { url: "/og/research.png", width: 1200, height: 630, alt: "Finance" };

export const metadata: Metadata = {
  title: seoTitle,
  description,
  alternates: { canonical: "/finance/" },
  openGraph: { title: seoTitle, description, url: "/finance/", type: "website", images: [image] },
  twitter: { card: "summary_large_image", title: seoTitle, description, images: [image.url] },
};

export default function FinancePage() {
  const posts = getResearchPosts();
  const skills = getAllSkills();

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: serializeJsonLd(
            collectionJsonLd({
              name: seoTitle,
              description,
              path: "/finance/",
              items: [
                ...posts.map((post) => ({
                  name: post.title,
                  url: `${DATA.url}/blog/${post.slug}/`,
                  description: post.description,
                })),
                ...skills.map((skill) => ({
                  name: skill.title,
                  url: `${DATA.url}/finance/skills/${skill.slug}/`,
                  description: skill.description,
                })),
              ],
            })
          ),
        }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: serializeJsonLd(breadcrumbJsonLd([{ name: "Finance", path: "/finance/" }])),
        }}
      />

      <header className="mb-6 xl:mb-10">
        <h1 className="text-3xl font-semibold tracking-tight">Finance</h1>
        <p className="mt-3 text-base leading-relaxed text-muted-foreground">
          How I research stocks and think about money, with articles and AI skills you can use in your own research.
        </p>
        <InstagramNote className="mt-3 text-sm leading-relaxed text-muted-foreground" />
        <p className="mt-3 font-mono text-xs text-muted-foreground">
          For learning only. Nothing here is investment advice.
        </p>
      </header>

      <div className="relative">
        {skills.length > 0 && (
          <aside
            aria-labelledby="skills-h"
            className="mb-8 xl:absolute xl:top-0 xl:left-full xl:mb-0 xl:ml-10 xl:h-full xl:w-56"
          >
            <div className="xl:sticky xl:top-12 xl:max-h-[calc(100dvh-6rem)] xl:overflow-y-auto xl:p-1">
              <h2 id="skills-h" className="scroll-mt-6 text-lg font-semibold tracking-tight xl:font-mono xl:text-xs xl:font-normal xl:text-muted-foreground">
                Skills
              </h2>
              <ul className="-mx-1 mt-3 flex snap-x snap-mandatory gap-3 overflow-x-auto px-1 pb-1 xl:mx-0 xl:block xl:space-y-3 xl:overflow-visible xl:p-0">
                {skills.map((skill) => (
                  <li
                    key={skill.slug}
                    className="w-64 max-w-[85%] shrink-0 snap-start rounded-lg border p-3.5 only:w-full only:max-w-full xl:w-full xl:max-w-full"
                  >
                    <h3 className="text-sm font-medium">
                      <Link
                        href={`/finance/skills/${skill.slug}/`}
                        className="underline decoration-border underline-offset-4 hover:text-link hover:decoration-link"
                      >
                        {skill.title}
                      </Link>
                    </h3>
                    <p className="mt-1.5 text-sm leading-snug text-muted-foreground">
                      {skill.description.split(/(?<=[.!?])\s+/, 1)[0]}
                    </p>
                    <div className="mt-3 font-mono text-xs"><SkillDownload slug={skill.slug} /></div>
                  </li>
                ))}
              </ul>
            </div>
          </aside>
        )}

        <section aria-labelledby="articles-h">
          <h2 id="articles-h" className="mb-2 scroll-mt-6 text-lg font-semibold tracking-tight">Articles</h2>
          <FinancePostList
            posts={posts.map(({ slug, title, date, tags }) => ({ slug, title, date, tags, dateLabel: formatDate(date) }))}
          />
        </section>
      </div>
    </>
  );
}
