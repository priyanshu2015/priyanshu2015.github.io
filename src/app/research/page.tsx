import type { Metadata } from "next";
import { MovedPage } from "@/components/moved-page";

export const metadata: Metadata = {
  title: "Finance",
  alternates: { canonical: "/finance/" },
};

export default function LegacyFinancePage() {
  return <MovedPage to="/finance/" title="Finance" />;
}
