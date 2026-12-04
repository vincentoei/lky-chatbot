/* Paste into the console on the NAS speech search-results page.
 * Reads public result metadata only. No PDFs, uploads or credential extraction.
 * Waits three seconds between pages; stops on errors or verification pages.
 * Always saves collected pages, even if a later page fails.
 */
(async () => {
  const origin = "https://www.nas.gov.sg";
  const path = "/archivesonline/speeches/search-result";
  if (location.origin !== origin || location.pathname !== path) {
    throw new Error("Run this on the NAS speech search-results page.");
  }
  if (window.nasCatalogueExport?.running) {
    throw new Error("An export is already running. Use nasCatalogueExport.cancel() to stop it.");
  }
  const base = new URL(location.href);
  const pageSize = Number(base.searchParams.get("max-display") || "20");
  if (!Number.isInteger(pageSize) || pageSize < 1 || pageSize > 100) {
    throw new Error("Unexpected page size; use NAS's normal display settings.");
  }
  const controller = new AbortController();
  window.nasCatalogueExport = { running: true, cancel: () => controller.abort() };
  const exported = { ok: true, items: [], catalogue_run: {
    started_at: new Date().toISOString(), query_url: base.href,
    completed: false, stop_reason: null, delay_ms: 3000,
  } };
  const clean = (text) => (text || "").replace(/\s+/g, " ").trim();
  const link = (href) => new URL(href, origin).href.replace(/\(/g, "%28").replace(/\)/g, "%29");
  const read = (doc, url) => {
    const ranges = [...doc.body.textContent.matchAll(/(\d+)\s*[-–]\s*(\d+)\s+of\s+(\d+)\s+items/gi)];
    if (!ranges.length || ranges.some((r) => r.slice(1).join() !== ranges[0].slice(1).join())) {
      throw new Error("Missing result counts: page may require human verification. Stopping.");
    }
    const [start, end, total] = ranges[0].slice(1).map(Number);
    const records = [...doc.querySelectorAll(".searchResultItem")];
    if (records.length !== end - start + 1) throw new Error("Result count mismatch. Stopping.");
    const blocks = records.map((record) => {
      const title = record.querySelector("a.linkRow");
      const date = clean(record.querySelector(".date")?.textContent);
      if (!title || !/^\d{2}\/\d{2}\/\d{4}$/.test(date)) throw new Error("Incomplete record metadata. Stopping.");
      const speaker = clean(record.querySelector(".speaker")?.textContent);
      const agency = clean(record.querySelector(".source")?.textContent);
      const attachments = [...record.querySelectorAll("a[href]")]
        .map((a) => link(a.getAttribute("href")))
        .filter((u) => u.startsWith(`${origin}/archivesonline/data/pdfdoc/`));
      return `[${clean(title.textContent)}](${link(title.getAttribute("href"))})\n\n`
        + `${speaker ? speaker + " | " : ""}${date}\n\n${agency}\n\n`
        + [...new Set(attachments)].map((u) => `[Attachment](${u})`).join("\n");
    });
    return { item: { url, text: `${start} - ${end} of ${total} items\n\n${blocks.join("\n\n* * *\n\n")}` }, start, end, total };
  };
  try {
    const initial = read(document, location.href);
    // The visible page is already available even if an earlier page cannot be
    // fetched. Preserve it immediately rather than waiting for its ordinal.
    exported.items.push(initial.item);
    const currentPage = Number(base.searchParams.get("page-num") || "1");
    if (initial.start !== (currentPage - 1) * pageSize + 1
        || initial.end !== Math.min(currentPage * pageSize, initial.total)) {
      throw new Error("Visible page range disagrees with its URL; saved for manual review.");
    }
    const pages = Math.ceil(initial.total / pageSize);
    if (pages > 250) throw new Error("More than 250 pages; narrow the query before exporting.");
    for (let number = 1; number <= pages; number++) {
      if (controller.signal.aborted) throw new Error("Cancelled by user.");
      const url = new URL(base);
      url.searchParams.set("page-num", String(number));
      if (number === currentPage) {
        console.log(`NAS catalogue: page ${number}/${pages} already captured.`);
        continue;
      }
      await new Promise((resolve) => setTimeout(resolve, 3000));
      const response = await fetch(url, { signal: controller.signal, credentials: "same-origin" });
      if (!response.ok) throw new Error(`HTTP ${response.status}; stopped without retries.`);
      const html = await response.text();
      const result = read(new DOMParser().parseFromString(html, "text/html"), url.href);
      if (result.start !== (number - 1) * pageSize + 1 || result.end !== Math.min(number * pageSize, initial.total)
          || result.total !== initial.total) throw new Error("Pagination shifted during export; inspect partial data.");
      exported.items.push(result.item);
      console.log(`NAS catalogue: page ${number}/${pages}, ${result.end}/${initial.total} records.`);
    }
    exported.catalogue_run.completed = true;
  } catch (error) {
    exported.catalogue_run.stop_reason = String(error.message || error);
    console.warn(exported.catalogue_run.stop_reason);
  } finally {
    window.nasCatalogueExport.running = false;
    exported.catalogue_run.finished_at = new Date().toISOString();
    if (exported.items.length) {
      exported.items.sort((a, b) => Number.parseInt(a.text, 10) - Number.parseInt(b.text, 10));
      const objectUrl = URL.createObjectURL(new Blob([JSON.stringify(exported, null, 2)], { type: "application/json" }));
      const download = document.createElement("a");
      download.href = objectUrl;
      download.download = "nas-search-metadata.json";
      download.click();
      setTimeout(() => URL.revokeObjectURL(objectUrl), 10000);
      console.log("Saved nas-search-metadata.json containing only result metadata.", exported.catalogue_run);
    }
  }
})();
