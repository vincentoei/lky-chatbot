"use client";

import { FormEvent, useRef, useState } from "react";

type Status = "idle" | "waiting" | "streaming" | "done" | "error";
type Evidence = {
  citation_id: string; passage_id: string; title: string; url: string;
  author: string; speaker: string; type: string; event_date: string | null;
  publication_date: string | null; locators: string[]; context: string; text: string;
  permitted_use: { status: string; display: boolean };
};

type Exchange = { question: string; answer: string };
type PastAnswer = Exchange & { sources: Evidence[]; unknownCitations: boolean; limited: boolean };

// Same conservative byte-token budget as the API, including JSON framing.
function boundHistory(history: Exchange[]): Exchange[] {
  const encoder = new TextEncoder();
  const fits = (turns: Exchange[]) => encoder.encode(JSON.stringify(turns)).length <= 6000;
  let selected: Exchange[] = [];
  for (const turn of history.slice(-6).reverse()) {
    if (fits([turn, ...selected])) selected = [turn, ...selected];
    else {
      if (!selected.length) {
        let answer = turn.answer.slice(0, 7980);
        while (answer) {
          const shortened = { question: turn.question, answer: answer + " [truncated]" };
          if (fits([shortened])) { selected = [shortened]; break; }
          answer = answer.slice(0, -128);
        }
      }
      break;
    }
  }
  return selected;
}

export default function Chat() {
  const [question, setQuestion] = useState("");
  const [submitted, setSubmitted] = useState("");
  const [answer, setAnswer] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [error, setError] = useState("");
  const [limited, setLimited] = useState(false);
  const [sources, setSources] = useState<Evidence[]>([]);
  const [unknownCitations, setUnknownCitations] = useState(false);
  const history = useRef<Exchange[]>([]);
  const [previous, setPrevious] = useState<PastAnswer[]>([]);
  const controller = useRef<AbortController | null>(null);
  const busy = status === "waiting" || status === "streaming";

  async function ask(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || !question.trim()) return;
    const currentQuestion = question.trim();
    if (status === "done") {
      setPrevious(old => [...old, { question: submitted, answer, sources, unknownCitations, limited }].slice(-5));
    }
    setSubmitted(currentQuestion);
    setAnswer("");
    setError("");
    setLimited(false);
    setSources([]);
    setUnknownCitations(false);
    setStatus("waiting");
    const abort = new AbortController();
    controller.current = abort;
    let completedAnswer = "";
    let reader: ReadableStreamDefaultReader<string> | undefined;
    try {
      const response = await fetch("/api/chat", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: currentQuestion, history: history.current }),
        signal: AbortSignal.any([abort.signal, AbortSignal.timeout(55_000)]),
      });
      if (!response.ok) {
        const data = await response.json().catch(() => null);
        throw new Error(data?.detail ?? "The demo could not answer. Please try again.");
      }
      if (!response.body) throw new Error("The answer stream is unavailable. Please try again.");
      reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
      let buffer = "";
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += value;
        let newline;
        while ((newline = buffer.indexOf("\n")) !== -1) {
          const line = buffer.slice(0, newline);
          buffer = buffer.slice(newline + 1);
          if (!line.trim()) continue;
          const item = JSON.parse(line);
          if (item.type === "delta" && typeof item.text === "string") {
            completedAnswer += item.text;
            setAnswer((previous) => previous + item.text);
            setStatus("streaming");
          } else if (item.type === "sources" && Array.isArray(item.sources)) {
            setSources(item.sources.filter((source: Evidence) =>
              source.permitted_use?.display && /^E\d+$/.test(source.citation_id) &&
              typeof source.url === "string" && source.url.startsWith("https://")));
            setUnknownCitations(Boolean(item.unknown_citations?.length));
          } else if (item.type === "done") {
            setLimited(item.finish_reason === "length");
            history.current = boundHistory([...history.current, { question: currentQuestion, answer: completedAnswer }]);
            setQuestion("");
            setStatus("done");
            return;
          } else if (item.type === "error") {
            throw new Error(item.message);
          } else {
            throw new Error("The answer stream was invalid. Please try again.");
          }
        }
      }
      throw new Error("The connection ended before the answer finished. Please try again.");
    } catch (cause) {
      setStatus("error");
      setError(abort.signal.aborted ? "Generation stopped. The answer is incomplete." :
        cause instanceof Error ? cause.message : "The answer could not finish. Please try again.");
    } finally {
      await reader?.cancel().catch(() => {});
      controller.current = null;
    }
  }

  return (
    <main className="mx-auto flex min-h-dvh w-full max-w-3xl flex-col px-5 py-10 sm:px-10 sm:py-16">
      <header className="mb-10">
        <h1 className="mb-4 text-4xl sm:text-5xl">A question for the LKY persona</h1>
        <p className="notice">This persona is an interpretation of Lee Kuan Yew’s voice, not the historical person.
          Answers use a small collection of historical evidence when relevant. Inspect the cited passages
          to check their support and context. Generated interpretations are not historical quotations.</p>
      </header>
      <form onSubmit={ask} className="mb-10">
        <label htmlFor="question" className="mb-2 block font-semibold">Your question in English</label>
        <textarea id="question" value={question} onChange={(event) => setQuestion(event.target.value)}
          maxLength={2000} required rows={4} disabled={busy}
          placeholder="Why was Lee concerned about British withdrawal from Southeast Asia in 1967?" aria-describedby="question-help"
          className="w-full resize-y rounded-lg border p-4" />
        <div className="mt-3 flex flex-wrap items-center justify-between gap-4">
          <p id="question-help" className="text-sm">{question.length.toLocaleString()} / 2,000 characters</p>
          <div className="flex gap-3">
            {busy && <button type="button" className="secondary" onClick={() => controller.current?.abort()}>Stop</button>}
            <button type="submit" disabled={busy || !question.trim()}>{busy ? "Answering…" : "Ask question"}</button>
          </div>
        </div>
      </form>
      {previous.length > 0 && <details className="mb-8 border-t pt-5">
        <summary className="cursor-pointer font-semibold">Earlier in this chat</summary>
        {previous.map((turn, index) => <article key={index} className="mt-6 border-t pt-5">
          <h3 className="mb-4 break-words font-semibold">{turn.question}</h3>
          <p className="mb-4 text-sm">{turn.limited ? "Complete · Output limit reached" : "Complete"}</p>
          <AnswerEvidence answer={turn.answer} sources={turn.sources} status="done"
            unknownCitations={turn.unknownCitations} prefix={`previous-${index}-`} />
        </article>)}
      </details>}
      <section aria-labelledby="answer-heading" aria-busy={busy} className="border-t pt-7">
        <h2 id="answer-heading" className="mb-3 text-xl font-semibold">{submitted ? "Persona interpretation" : "Start with a question"}</h2>
        {submitted && <p className="mb-5 break-words font-semibold">{submitted}</p>}
        <p role="status" className="mb-4 text-sm">
          {status === "idle" && "Ask a question, then follow up. Recent exchanges provide context; refreshing clears this chat."}
          {status === "waiting" && "Finding evidence and preparing an answer… This may take a moment after a cold start."}
          {status === "streaming" && "Receiving answer…"}
          {status === "done" && (limited ? "Complete · Output limit reached" : "Complete")}
          {status === "error" && "Incomplete · Answer could not finish"}
        </p>
        <AnswerEvidence answer={answer} sources={sources} status={status} unknownCitations={unknownCitations} />
        {error && <p role="alert" className="error mt-5 rounded-lg border p-4">{error}</p>}
      </section>
      <footer className="mt-auto pt-12 text-sm">Controlled test access · Up to six recent exchanges provide context · Refresh to clear</footer>
    </main>
  );
}

function AnswerEvidence({ answer, sources, status, unknownCitations, prefix = "" }: {
  answer: string; sources: Evidence[]; status: Status; unknownCitations: boolean; prefix?: string;
}) {
  function showEvidence(id: string) {
    const passage = document.getElementById(`${prefix}evidence-${id}`) as HTMLDetailsElement | null;
    if (passage) {
      passage.open = true;
      passage.querySelector("summary")?.focus();
      passage.scrollIntoView({ block: "nearest" });
    }
  }

  return <>
        {answer && <div className="answer whitespace-pre-wrap break-words leading-8">{
          answer.split(/(\[E\d+\])/g).map((part, position) => {
            const id = part.match(/^\[(E\d+)\]$/)?.[1];
            return id && sources.some((source) => source.citation_id === id)
              ? <button key={position} type="button" className="citation" aria-label={`Read evidence ${id}`}
                  onClick={() => showEvidence(id)}>{part}</button>
              : <span key={position}>{id && status === "done" ? "[unverified reference]" : part}</span>;
          })
        }</div>}
        {unknownCitations && <p className="mt-4 text-sm">An unverified reference was omitted from the evidence list.</p>}
        {sources.length > 0 && <section aria-labelledby={`${prefix}evidence-heading`} className="mt-8">
          <h3 id={`${prefix}evidence-heading`} className="mb-3 text-lg font-semibold">Evidence behind this answer</h3>
          <p className="mb-4 text-sm">These passages are cited by the answer. A citation identifies its source; check whether the passage supports the claim.</p>
          {sources.map((source) => <details id={`${prefix}evidence-${source.citation_id}`} key={source.passage_id} className="evidence border-t py-4">
            <summary className="cursor-pointer font-semibold">[{source.citation_id}] {source.title}</summary>
            <div className="pt-4">
              <dl className="mb-4 grid gap-x-3 gap-y-1 text-sm sm:grid-cols-[auto_1fr]">
                <dt className="font-semibold">Event date</dt><dd>{source.event_date ?? "Not recorded"}</dd>
                <dt className="font-semibold">Published</dt><dd>{source.publication_date ?? "Not recorded"}</dd>
                <dt className="font-semibold">Location</dt><dd>{source.locators.join("; ")}</dd>
                <dt className="font-semibold">Recorded by</dt><dd>{source.author}</dd>
                <dt className="font-semibold">Speakers</dt><dd>{source.speaker}</dd>
              </dl>
              <p className="mb-4 text-sm leading-6">{source.context}</p>
              <blockquote className="whitespace-pre-wrap break-words leading-7">{source.text}</blockquote>
              <p className="mt-4 text-sm"><a href={source.url} target="_blank" rel="noopener noreferrer">Open original source (new tab)</a>
                {" · "}{source.permitted_use.status}</p>
            </div>
          </details>)}
        </section>}
  </>;
}
