import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Route, Routes } from "react-router-dom";

import { AppShell } from "./components/layout/AppShell";
import { DemoFlowProvider } from "./components/flow/DemoFlowProvider";
import { AskPage } from "./pages/AskPage";
import { DrawPage } from "./pages/DrawPage";
import { HomePage } from "./pages/HomePage";
import { ArchivePage } from "./pages/ArchivePage";
import { CardDetailPage } from "./pages/CardDetailPage";
import { LibraryPage } from "./pages/LibraryPage";
import { ReadingPage } from "./pages/ReadingPage";
import { PlaceholderPage } from "./pages/PlaceholderPage";
import { RevealPage } from "./pages/RevealPage";
import { TalismanLabPage } from "./pages/TalismanLabPage";
import { TalismanStudioPage } from "./pages/TalismanStudioPage";
import { TalismanGuidancePage } from "./pages/TalismanGuidancePage";

const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 60_000, retry: 1 } },
});

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <DemoFlowProvider>
        <AppShell>
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/ask" element={<AskPage />} />
            <Route path="/draw" element={<DrawPage />} />
            <Route path="/reveal" element={<RevealPage />} />
            <Route path="/auth" element={<PlaceholderPage eyebrow="A private space" title="Sign in when you are ready" body="Authentication is intentionally not active in this preview. Your question stays in this browser session only." />} />
            <Route path="/reading" element={<ReadingPage />} />
            <Route path="/card/:slug" element={<CardDetailPage />} />
            <Route path="/archive" element={<ArchivePage />} />
            <Route path="/library" element={<LibraryPage />} />
            <Route path="/studio/lab" element={<TalismanLabPage />} />
            <Route path="/studio/intention" element={<TalismanStudioPage key="studio-intention" />} />
            <Route path="/studio" element={<TalismanStudioPage key="studio-editor" />} />
            <Route path="/studio/guidance" element={<TalismanGuidancePage />} />
            <Route path="*" element={<PlaceholderPage eyebrow="A quiet wrong turn" title="This page has not been drawn yet" body="Return to the beginning and make room for a different question." />} />
          </Routes>
        </AppShell>
      </DemoFlowProvider>
    </QueryClientProvider>
  );
}
