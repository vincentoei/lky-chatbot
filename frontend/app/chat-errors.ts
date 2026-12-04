// Shared by the proxy and browser; never display upstream error bodies.
export function requestErrorMessage(status: number): string {
  const messages: Record<number, string> = {
    401: "Demo access is unavailable. Reload the page or contact the demo owner.",
    403: "Submit your question from this demo page. Reload and try again.",
    413: "Request too large. Shorten your question.",
    415: "The question could not be sent. Reload the page and try again.",
    422: "Enter a question of at most 2,000 characters.",
    429: "The demo is busy. Please try again later.",
    503: "The answer service is unavailable. Try again, or include the topic in your question. Contact the demo owner if this continues.",
  };
  return messages[status] ?? "The answer service could not be reached. Please try again.";
}
