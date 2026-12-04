"use client";

import { FormEvent, useRef, useState } from "react";

type Status = "idle" | "waiting" | "streaming" | "done" | "error";

export default function Chat() {
  const [question, setQuestion] = useState("");
  const [submitted, setSubmitted] = useState("");
  const [answer, setAnswer] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [error, setError] = useState("");
  const [limited, setLimited] = useState(false);
  const controller = useRef<AbortController | null>(null);
  const busy = status === "waiting" || status === "streaming";

  async function ask(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || !question.trim()) return;
    setSubmitted(question.trim());
    setAnswer("");
    setError("");
    setLimited(false);
    setStatus("waiting");
    const abort = new AbortController();
    controller.current = abort;
    let reader: ReadableStreamDefaultReader<string> | undefined;
    try {
      const response = await fetch("/api/chat", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question.trim() }),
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
            setAnswer((previous) => previous + item.text);
            setStatus("streaming");
          } else if (item.type === "done") {
            setLimited(item.finish_reason === "length");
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
          This prompt-only baseline has no verified historical evidence. Answers are generated interpretations,
          not historical quotations. Source citations are unavailable.</p>
      </header>
      <form onSubmit={ask} className="mb-10">
        <label htmlFor="question" className="mb-2 block font-semibold">Your question in English</label>
        <textarea id="question" value={question} onChange={(event) => setQuestion(event.target.value)}
          maxLength={2000} required rows={4} disabled={busy}
          placeholder="What makes a country resilient?" aria-describedby="question-help"
          className="w-full resize-y rounded-lg border p-4" />
        <div className="mt-3 flex flex-wrap items-center justify-between gap-4">
          <p id="question-help" className="text-sm">{question.length.toLocaleString()} / 2,000 characters</p>
          <div className="flex gap-3">
            {busy && <button type="button" className="secondary" onClick={() => controller.current?.abort()}>Stop</button>}
            <button type="submit" disabled={busy || !question.trim()}>{busy ? "Answering…" : "Ask question"}</button>
          </div>
        </div>
      </form>
      <section aria-labelledby="answer-heading" aria-busy={busy} className="border-t pt-7">
        <h2 id="answer-heading" className="mb-3 text-xl font-semibold">{submitted ? "Persona interpretation" : "Start with a question"}</h2>
        {submitted && <p className="mb-5 break-words font-semibold">{submitted}</p>}
        <p role="status" className="mb-4 text-sm">
          {status === "idle" && "Ask about life, governance, or a hypothetical situation. Each question is independent in this baseline."}
          {status === "waiting" && "Connecting to the generator… This may take a moment after a cold start."}
          {status === "streaming" && "Receiving answer…"}
          {status === "done" && (limited ? "Complete · Output limit reached" : "Complete")}
          {status === "error" && "Incomplete · Answer could not finish"}
        </p>
        {answer && <div className="answer whitespace-pre-wrap break-words leading-8">{answer}</div>}
        {error && <p role="alert" className="error mt-5 rounded-lg border p-4">{error}</p>}
      </section>
      <footer className="mt-auto pt-12 text-sm">Controlled test access · Prompt-only baseline · No chat is saved</footer>
    </main>
  );
}
