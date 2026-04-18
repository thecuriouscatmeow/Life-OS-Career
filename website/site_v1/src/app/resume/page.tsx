import type { Metadata } from "next";
import { ResumeViewerLoader } from "./ResumeViewerLoader";

export const metadata: Metadata = {
  title: "Saahil Basak — Resume",
  description: "Resume of Saahil Basak — Backend & Systems Engineer.",
};

export default function ResumePage() {
  return <ResumeViewerLoader />;
}
