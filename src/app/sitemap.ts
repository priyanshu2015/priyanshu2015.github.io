import type { MetadataRoute } from "next";
import { DATA } from "@/data/resume";
import { RESOURCES_UPDATED } from "@/data/resources";
import { getAllPosts } from "@/lib/posts";
import { getAllSkills } from "@/lib/skills";

// Required for output: "export" — emits a static sitemap.xml at build time.
export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const posts = getAllPosts();
  const latestBySection = (section: "research" | undefined) =>
    posts.filter((post) => post.section === section).map((post) => post.updated ?? post.date).sort().at(-1);

  // Trailing slashes throughout: next.config sets trailingSlash: true, so the canonical
  // URL of every page ends in "/". A sitemap entry without one points at a URL that
  // then declares a different canonical, which is a self-inflicted SEO muddle.
  return [
    {
      url: `${DATA.url}/`,
      changeFrequency: "monthly",
      priority: 1,
    },
    {
      url: `${DATA.url}/playbook/`,
      changeFrequency: "monthly",
      priority: 0.7,
    },
    {
      url: `${DATA.url}/resources/`,
      lastModified: RESOURCES_UPDATED,
      changeFrequency: "monthly",
      priority: 0.7,
    },
    {
      url: `${DATA.url}/finance/`,
      lastModified: latestBySection("research"),
      changeFrequency: "monthly",
      priority: 0.8,
    },
    ...getAllSkills().map((skill) => ({
      url: `${DATA.url}/finance/skills/${skill.slug}/`,
      changeFrequency: "monthly" as const,
      priority: 0.6,
    })),
    {
      url: `${DATA.url}/blog/`,
      lastModified: latestBySection(undefined),
      changeFrequency: "weekly",
      priority: 0.8,
    },
    {
      url: `${DATA.url}/privacy/`,
      changeFrequency: "yearly",
      priority: 0.2,
    },
    ...posts.map((post) => ({
      url: `${DATA.url}/blog/${post.slug}/`,
      lastModified: post.updated ?? post.date,
      changeFrequency: "yearly" as const,
      priority: 0.6,
    })),
  ];
}
