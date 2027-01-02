import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { MDXRemote } from "next-mdx-remote/rsc";
import rehypePrettyCode from "rehype-pretty-code";
import rehypeSlug from "rehype-slug";
import remarkGfm from "remark-gfm";
import { getAllPosts, getPostBySlug, formatDate, readingTime } from "@/lib/posts";
import { extractToc } from "@/lib/toc";
import { PostToc } from "@/components/post-toc";
import { PostFeedback } from "@/components/post-feedback";
import { InstagramNote } from "@/components/instagram-note";
import { mdxComponents } from "@/components/mdx/mdx-components";
import { blogPostingJsonLd, breadcrumbJsonLd, postImage, serializeJsonLd } from "@/lib/json-ld";
import { DATA } from "@/data/resume";

type Params = { slug: string };

/** Tells the static export which /blog/* pages to emit. */
export function generateStaticParams(): Params[] {
  return getAllPosts().map((post) => ({ slug: post.slug }));
}

export async function generateMetadata({
  params,
}: {
  params: Promise<Params>;
}): Promise<Metadata> {
  const { slug } = await params;
  const post = getPostBySlug(slug);

  if (!post) return { title: "Not found" };

  const url = `/blog/${post.slug}/`;

  // Posts carry their own thumbnail, which already reads as a title card. Posts without
  // one get a generated card with their title (scripts/generate-og.mjs).
  const image = postImage(post);

  const title = post.seoTitle ?? post.title;
  const description = post.seoDescription ?? post.description;

  return {
    title,
    description,
    alternates: { canonical: url },
    ...(post.tags.length > 0 ? { keywords: post.tags } : {}),
    openGraph: {
      title,
      description,
      url,
      type: "article",
      publishedTime: post.date,
      ...(post.updated ? { modifiedTime: post.updated } : {}),
      authors: [DATA.name],
      images: [{ url: image, width: 1200, height: 630, alt: post.title }],
      ...(post.tags.length > 0 ? { tags: post.tags } : {}),
    },
    twitter: {
      card: "summary_large_image",
      title,
      description,
      images: [image],
    },
  };
}

// Shiki highlights at build time and emits both themes, which globals.css swaps
// between. No highlighter reaches the browser.
const prettyCodeOptions = {
  theme: { light: "github-light", dark: "github-dark" },
  keepBackground: false,
} as const;

export default async function PostPage({
  params,
}: {
  params: Promise<Params>;
}) {
  const { slug } = await params;
  const post = getPostBySlug(slug);

  if (!post) notFound();

  const parent =
    post.section === "research"
      ? { name: "Finance", path: "/finance/" }
      : { name: "Writing", path: "/blog/" };

  // A contents list is only worth showing once there are a few sections to jump between.
  const sections = extractToc(post.content);
  const toc = sections.length >= 5 ? sections : [];

  return (
    <article className="relative">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: serializeJsonLd(blogPostingJsonLd(post)),
        }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: serializeJsonLd(
            breadcrumbJsonLd([
              parent,
              { name: post.title, path: `/blog/${post.slug}/` },
            ])
          ),
        }}
      />

      <Link
        href={parent.path}
        className="mb-10 inline-flex items-center gap-1.5 font-mono text-xs text-muted-foreground transition-colors hover:text-foreground"
      >
        <ArrowLeft className="size-3" aria-hidden />
        {parent.name}
      </Link>

      <header className="mb-10">
        <h1 className="text-2xl font-semibold leading-tight tracking-tight sm:text-3xl">
          {post.title}
        </h1>
        <div className="mt-4 flex flex-wrap items-center gap-x-3 gap-y-1 font-mono text-xs text-muted-foreground">
          <span>Published: <time dateTime={post.date}>{formatDate(post.date)}</time></span>
          <span aria-hidden>·</span>
          <span>Updated at: <time dateTime={post.updated ?? post.date}>{formatDate(post.updated ?? post.date)}</time></span>
          <span aria-hidden>·</span>
          <span>{readingTime(post.content)} min read</span>
          {post.tags.length > 0 ? (
            <>
              <span aria-hidden>·</span>
              {post.section === "research" ? (
                <span className="flex flex-wrap gap-x-2 gap-y-1">
                  {post.tags.map((tag) => (
                    <Link
                      key={tag}
                      href={`/finance/?tag=${encodeURIComponent(tag)}#articles-h`}
                      className="rounded border px-1.5 py-0.5 transition-colors hover:border-link hover:text-link"
                    >
                      {tag}
                    </Link>
                  ))}
                </span>
              ) : (
                <span>{post.tags.join(", ")}</span>
              )}
            </>
          ) : null}
        </div>
        {/* Research pieces open straight into the text; the description still feeds search and RSS. */}
        {post.description && !post.section ? (
          <p className="mt-5 text-base leading-relaxed text-muted-foreground">
            {post.description}
          </p>
        ) : null}
      </header>

      <PostToc items={toc}>
        <PostFeedback slug={post.slug} />
      </PostToc>

      <div className="prose max-w-none dark:prose-invert prose-headings:scroll-mt-6 prose-headings:font-semibold prose-headings:tracking-tight prose-a:font-normal prose-a:underline-offset-2 prose-img:rounded-md prose-img:border">
        <MDXRemote
          source={post.content}
          components={mdxComponents}
          options={{
            mdxOptions: {
              remarkPlugins: [remarkGfm],
              rehypePlugins: [
                rehypeSlug,
                [rehypePrettyCode, prettyCodeOptions],
              ],
            },
          }}
        />
      </div>

      {post.section === "research" ? (
        <InstagramNote className="mt-10 border-t pt-5 text-sm leading-relaxed text-muted-foreground" />
      ) : null}
    </article>
  );
}
