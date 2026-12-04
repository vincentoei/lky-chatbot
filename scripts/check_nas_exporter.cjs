/* Offline regression checks: every browser request is intercepted locally. */
const { chromium } = require('../frontend/node_modules/playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');

function resultPage(number, date, total, missingTitle = false) {
  return `<html><body><div>${number} - ${number} of ${total} items</div>
    <div class="searchResultItem">
      <input class="checkbox" value="synthetic-${number}">
      ${missingTitle ? '' : `<a class="linkRow" href="/archivesonline/speeches/record-details/synthetic-${number}">Synthetic metadata fixture ${number}</a>`}
      <span class="speaker">Lee, Kuan Yew</span><span class="date">${date}</span>
      <p class="source">Synthetic test agency</p>
      <a href="/archivesonline/data/pdfdoc/196701010${number}/fixture.pdf">PDF</a>
    </div></body></html>`;
}

(async () => {
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'lky-nas-exporter-'));
  const browser = await chromium.launch({ headless: true, channel: process.env.SMOKE_BROWSER_CHANNEL || undefined });
  try {
   const cases = [
     {name: 'missing-date', initial: 1, start: 1, total: 2, date: '', completed: true, ranges: [1, 2], requests: [1, 2]},
     {name: 'partial-date', initial: 1, start: 1, total: 2, date: '04/1967', completed: true, ranges: [1, 2], requests: [1, 2]},
     {name: 'missing-title', initial: 1, start: 1, total: 2, date: '02/01/1967', missingTitle: true, completed: true, ranges: [1, 2], requests: [1, 2]},
     {name: 'verification', initial: 1, start: 1, total: 2, date: '02/01/1967', verification: true, completed: false, ranges: [1], requests: [1, 2]},
     {name: 'later-page', initial: 2, start: 1, total: 2, date: '02/01/1967', verification: true, completed: false, ranges: [2], requests: [2, 1]},
     {name: 'resume', initial: 1, start: 3, total: 3, date: '03/01/1967', completed: true, ranges: [1, 3], requests: [1, 3]},
   ];
   const chosen = process.argv.indexOf('--case');
   const selected = chosen >= 0 ? cases.filter(c => c.name === process.argv[chosen + 1]) : cases;
   assert(selected.length, 'Unknown exporter case');
   for (const test of selected) {
    const page = await browser.newPage({ acceptDownloads: true });
    const requests = [];
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url());
      assert.equal(url.origin, 'https://www.nas.gov.sg');
      assert.equal(url.pathname, '/archivesonline/speeches/search-result');
      const number = Number(url.searchParams.get('page-num') || '1');
      requests.push(number);
      const body = test.verification && number !== test.initial
        ? '<html><body>Verify that you are not a robot</body></html>'
        : resultPage(number, number === 1 ? '01/01/1967' : test.date, test.total, test.missingTitle && number === 2);
      return route.fulfill({ status: 200, contentType: 'text/html', body });
    });
    page.on('dialog', (dialog) => dialog.accept(String(test.start)));
    await page.goto(`https://www.nas.gov.sg/archivesonline/speeches/search-result?keywords=synthetic&max-display=1&page-num=${test.initial}`);
    const downloadPromise = page.waitForEvent('download', { timeout: 12000 });
    await page.evaluate(await fs.readFile(path.join(__dirname, 'export_nas_catalogue.js'), 'utf8'));
    const download = await downloadPromise;
    const output = path.join(directory, `${test.name}.json`);
    await download.saveAs(output);
    const exported = JSON.parse(await fs.readFile(output, 'utf8'));
    assert.equal(exported.catalogue_run.completed, test.completed,
      `Sparse metadata must be preserved, not stop pagination: ${exported.catalogue_run.stop_reason}`);
    assert.deepEqual(exported.items.map(item => item.range.start), test.ranges);
    assert.deepEqual(requests, test.requests);
    if (test.completed) assert.equal(exported.catalogue_run.requested_start_page, test.start);
    if (test.name === 'missing-date') assert.equal(exported.items[1].records[0].covering_date, '');
    if (test.name === 'partial-date') assert.equal(exported.items[1].records[0].covering_date, '04/1967');
    if (test.name === 'missing-title') {
      assert.equal(exported.items[1].records[0].title, '');
      assert.equal(exported.items[1].records[0].record_url, '');
      assert.equal(exported.items[1].records[0].record_id, 'synthetic-2');
    }
    if (test.name === 'resume') assert.equal(download.suggestedFilename(), 'nas-search-metadata-from-3.json');
    if (test.verification) assert.match(exported.catalogue_run.stop_reason, /human verification/);
    console.log(`PASS: ${test.name}`);
    await page.close();
   }
  } finally {
    await browser.close();
    await fs.rm(directory, { recursive: true, force: true });
  }
})().catch((error) => { console.error(error); process.exitCode = 1; });
