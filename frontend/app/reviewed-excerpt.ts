import reviewedNasIds from "./reviewed-nas-ids.json";

// Allowlist from the reviewed, display/redistribution-permitted manifest at this
// immutable commit. Update only alongside an explicitly reviewed corpus release.
const corpusCommit = "c98ff0429e58802b2aac619c4963b86d6f1d8bb5";
const permittedIds = new Set(reviewedNasIds);

export function reviewedExcerptUrl(originalUrl: string): string | null {
  const prefix = "https://www.nas.gov.sg/archivesonline/speeches/record-details/";
  if (!originalUrl.startsWith(prefix)) return null;
  const id = originalUrl.slice(prefix.length);
  return permittedIds.has(id)
    ? `https://github.com/vincentoei/lky-chatbot/blob/${corpusCommit}/backend/corpus/nas-${id}.json`
    : null;
}
