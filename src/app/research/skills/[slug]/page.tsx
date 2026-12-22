import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { MovedPage } from "@/components/moved-page";
import { getSkill } from "@/lib/skills";

export { generateStaticParams } from "@/app/finance/skills/[slug]/page";

type Params = { slug: string };

export async function generateMetadata({ params }: { params: Promise<Params> }): Promise<Metadata> {
  const skill = getSkill((await params).slug);
  if (!skill) notFound();

  return {
    title: `${skill.title} skill`,
    alternates: { canonical: `/finance/skills/${skill.slug}/` },
  };
}

export default async function LegacySkillPage({ params }: { params: Promise<Params> }) {
  const skill = getSkill((await params).slug);
  if (!skill) notFound();

  return <MovedPage to={`/finance/skills/${skill.slug}/`} title={skill.title} />;
}
