export type Resource = {
  title: string;
  href: string;
  by: string;
  format: string;
  note: string;
  thumb?: string;
  spotify?: string;
};

type ResourceSection = {
  id: string;
  title: string;
  items: Resource[];
};

type ResourceGroup = {
  id: string;
  title: string;
  items: [Resource, ...Resource[]];
  sections?: ResourceSection[];
};

export const RESOURCES_UPDATED = "2026-12-22";

/** YouTube thumbnail from a watch, youtu.be, or embed URL. Undefined for anything else. */
export function thumbnailFor(r: Resource): string | undefined {
  if (r.thumb) return r.thumb;
  const video = r.href.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/)([\w-]{11})/);
  return video ? `https://i.ytimg.com/vi/${video[1]}/mqdefault.jpg` : undefined;
}

export function resourcesIn(group: ResourceGroup): Resource[] {
  return [...group.items, ...(group.sections ?? []).flatMap((section) => section.items)];
}

export const RESOURCES: ResourceGroup[] = [
  {
    id: "direction",
    title: "Books & career",
    items: [
      {
        title: "The Almanack of Naval Ravikant",
        href: "https://www.navalmanack.com/almanack-of-naval-ravikant/table-of-contents",
        by: "Eric Jorgenson",
        format: "Book",
        note: "A free read on getting to know yourself, figuring out what to work on, and Naval's ideas on wealth and happiness.",
        thumb: "/images/resources/naval-almanack.jpg",
      },
      {
        title: "How to build a career you actually love",
        href: "https://www.ted.com/talks/bill_gurley_how_to_build_a_career_you_actually_love",
        by: "Bill Gurley",
        format: "TED talk",
        note: "On paying attention to what fascinates you when choosing a career.",
        thumb: "https://pi.tedcdn.com/r/talkstar-assets.s3.amazonaws.com/production/talks/talk_180789/723fcb38-8e0b-4c51-8bd9-bb6173158f31/BillGurley_2026-embed.jpg?quality=80&c=640%2C360&w=640",
      },
    ],
  },
  {
    id: "tools",
    title: "Using Claude & ChatGPT",
    items: [
      {
        title: "Prompt engineering best practices for ChatGPT",
        href: "https://help.openai.com/en/articles/10032626-prompt-engineering-best-practices-for-chatgpt",
        by: "OpenAI",
        format: "Guide",
        note: "Give ChatGPT context and a specific task, then refine your prompt based on the response.",
      },
      {
        title: "Practical tips on using Claude Code, by Boris Cherny",
        href: "https://www.youtube.com/watch?v=M8HuXu_bOco&t=1263s",
        by: "Solomon Alfred",
        format: "Video",
        note: "How the creator of Claude Code uses it day to day.",
      },
    ],
  },
  {
    id: "watch",
    title: "AI fundamentals & engineering",
    items: [
      {
        title: "Large Language Models explained briefly",
        href: "https://www.youtube.com/watch?v=LPZh9BOjkQs",
        by: "3Blue1Brown",
        format: "Video",
        note: "A short visual explanation of how language models generate text.",
      },
    ],
    sections: [
      {
        id: "ai-foundations",
        title: "Foundations & courses",
        items: [
          {
            title: "Deep Dive into LLMs like ChatGPT",
            href: "https://www.youtube.com/watch?v=7xTGNNLPyMI",
            by: "Andrej Karpathy",
            format: "Video",
            note: "How ChatGPT-like models are trained, end to end. Long, but worth it.",
          },
          {
            title: "Neural Networks: Zero to Hero",
            href: "https://karpathy.ai/zero-to-hero.html",
            by: "Andrej Karpathy",
            format: "Course",
            note: "Follow the full sequence from basic neural networks to building GPT.",
          },
          {
            title: "Let's build GPT: from scratch, in code",
            href: "https://www.youtube.com/watch?v=kCc8FmEb1nY",
            by: "Andrej Karpathy",
            format: "Coding walkthrough",
            note: "The GPT walkthrough from Zero to Hero, for readers ready to build a small model in Python.",
          },
          {
            title: "Hugging Face course",
            href: "https://huggingface.co/learn",
            by: "Hugging Face",
            format: "Course",
            note: "Free hands-on courses for LLMs, agents, and fine-tuning.",
          },
        ],
      },
      {
        id: "ai-systems",
        title: "Building AI systems",
        items: [
          {
            title: "Chip Huyen's blog",
            href: "https://huyenchip.com",
            by: "Chip Huyen",
            format: "Blog",
            note: "Start with her essay on building LLM applications for production to see what a real system needs.",
          },
          {
            title: "Eugene Yan",
            href: "https://eugeneyan.com",
            by: "Eugene Yan",
            format: "Blog",
            note: "Use his LLM patterns guide to plan your evals and decide whether you need retrieval or other components.",
          },
          {
            title: "Building effective agents",
            href: "https://www.anthropic.com/engineering/building-effective-agents",
            by: "Anthropic",
            format: "Article",
            note: "Choose the simplest workflow that can handle your task before reaching for an agent.",
          },
          {
            title: "Claude platform docs",
            href: "https://platform.claude.com/docs",
            by: "Anthropic",
            format: "Docs",
            note: "Build a baseline with a model call, then add tool use if the task calls for it.",
          },
          {
            title: "Ragas docs",
            href: "https://docs.ragas.io",
            by: "Ragas",
            format: "Docs",
            note: "If your prototype uses retrieval, test it with real questions and expected answers.",
          },
          {
            title: "Model Context Protocol",
            href: "https://modelcontextprotocol.io",
            by: "MCP",
            format: "Spec",
            note: "Use this when your application needs to connect to external tools or data.",
          },
          {
            title: "Lil'Log",
            href: "https://lilianweng.github.io",
            by: "Lilian Weng",
            format: "Blog",
            note: "Go deeper on agents, prompting, or model internals when you have a specific question.",
          },
        ],
      },
      {
        id: "staying-current",
        title: "Keeping up with AI",
        items: [
          {
            title: "Simon Willison's weblog",
            href: "https://simonwillison.net",
            by: "Simon Willison",
            format: "Blog",
            note: "Daily, honest notes on what new models and tools can actually do.",
          },
          {
            title: "Latent Space",
            href: "https://www.latent.space",
            by: "swyx & Alessio",
            format: "Podcast & newsletter",
            note: "Podcast and newsletter for AI engineers.",
            spotify: "https://open.spotify.com/show/2p7zZVwVF6Yk0Zsb4QmT7t",
          },
        ],
      },
    ],
  },
  {
    id: "computer-science",
    title: "Computer science",
    items: [
      {
        title: "Harvard CS50 (2026)",
        href: "https://www.youtube.com/watch?v=gmuTjeQUbTM",
        by: "freeCodeCamp.org",
        format: "Course",
        note: "Full CS foundation, free. Use the chapters to jump around.",
      },
      {
        title: "The Revolutionary Course",
        href: "https://youtube.com/playlist?list=PLLz6Bi1mIXhEE3NEaLz3xNn7JHBHNb34I",
        by: "Priyanshu Gupta",
        format: "Course",
        note: "Covers computer architecture, networking, operating systems, multithreading and asynchronous programming, in a practical way. Created in 2021.",
        thumb: "https://i.ytimg.com/vi/uZpkxZIJH54/mqdefault.jpg",
      },
    ],
  },
  {
    id: "business",
    title: "Business & trends",
    items: [
      {
        title: "WTF is with Nikhil Kamath",
        href: "https://podcasts.apple.com/us/podcast/wtf-is-with-nikhil-kamath/id1677107935",
        by: "Nikhil Kamath",
        format: "Podcast",
        note: "Conversations with founders and operators about how their industries work.",
        spotify: "https://open.spotify.com/show/5T1uhRS6IKKYuo9v0jcSrD",
      },
      {
        title: "Lex Fridman Podcast",
        href: "https://lexfridman.com/podcast/",
        by: "Lex Fridman",
        format: "Podcast",
        note: "Long-form conversations with founders, researchers, and engineers about technology, AI, and business.",
        spotify: "https://open.spotify.com/show/2MAi0BvDc6GTFvKFPXnkCL",
      },
    ],
  },
  {
    id: "ai-product",
    title: "AI product management",
    items: [
      {
        title: "Lenny's Newsletter",
        href: "https://www.lennysnewsletter.com/p/start-here",
        by: "Lenny Rachitsky",
        format: "Newsletter",
        note: "Practical essays on product strategy, growth, and AI.",
      },
      {
        title: "The Growth Podcast",
        href: "https://www.news.aakashg.com/s/product-growth-podcast",
        by: "Aakash Gupta",
        format: "Podcast",
        note: "Interviews on how product teams build with AI.",
        spotify: "https://open.spotify.com/show/0rUbg49hGb1SMMhXQHz0yO",
      },
      {
        title: "Your AI product needs evals",
        href: "https://hamel.dev/blog/posts/evals/",
        by: "Hamel Husain",
        format: "Article",
        note: "Use real examples to define what good looks like and catch quality problems before launch.",
      },
    ],
  },
  {
    id: "backend",
    title: "Backend & distributed systems",
    items: [
      {
        title: "Designing Data-Intensive Applications",
        href: "https://dataintensive.net",
        by: "Martin Kleppmann",
        format: "Book",
        note: "The book on storage, replication, streams, and consistency. Read it once, reread chapters often.",
      },
      {
        title: "System Design Primer",
        href: "https://github.com/donnemartin/system-design-primer",
        by: "Donne Martin",
        format: "Guide",
        note: "A free map of the concepts that come up in design interviews and real reviews.",
      },
      {
        title: "Google SRE Book",
        href: "https://sre.google/sre-book/table-of-contents/",
        by: "Google",
        format: "Book",
        note: "SLOs, error budgets, incident response. Essential once real clients depend on you.",
      },
    ],
  },
];
