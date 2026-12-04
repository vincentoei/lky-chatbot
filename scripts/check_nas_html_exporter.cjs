/* Offline browser-to-file checks; all archive requests are intercepted. */
const { chromium } = require('../frontend/node_modules/playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');

(async () => {
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'lky-nas-html-exporter-'));
  const browser = await chromium.launch({ headless: true, channel: process.env.SMOKE_BROWSER_CHANNEL || undefined });
  const catalogue = JSON.parse(await fs.readFile(path.join(__dirname, '../docs/evidence/issue-4-nas/catalogue.json'), 'utf8'));
  const htmlSources = catalogue.filter(r => r.eligible_for_review && !r.pdf_urls.length && r.html_urls.length);
  const bytes = Buffer.from('<html><meta charset="windows-1252"><p>Synthetic caf\xe9 source; not historical evidence.</p></html>', 'latin1');
  try {
    for (const test of [{name: 'verification', start: 1, blocked: true}, {name: 'resume', start: htmlSources.length, blocked: false}]) {
      const page = await browser.newPage({ acceptDownloads: true });
      const requests = [];
      await page.route('**/*', async route => {
        const request = route.request();
        assert.equal(new URL(request.url()).origin, 'https://www.nas.gov.sg');
        if (request.isNavigationRequest()) return route.fulfill({status: 200, contentType: 'text/html', body: '<html><body>NAS fixture</body></html>'});
        requests.push(request.url());
        if (test.blocked && requests.length === 2) return route.fulfill({status: 202,
          headers: {'x-amzn-waf-action': 'challenge'}, body: 'Verification required'});
        return route.fulfill({status: 200, contentType: 'text/html; charset=windows-1252', body: bytes});
      });
      page.on('dialog', dialog => dialog.accept(String(test.start)));
      await page.goto('https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005040401.htm');
      const downloadPromise = page.waitForEvent('download', {timeout: 12000});
      await page.evaluate(await fs.readFile(path.join(__dirname, 'export_nas_html.js'), 'utf8'));
      const download = await downloadPromise;
      const target = path.join(directory, `${test.name}.json`);
      await download.saveAs(target);
      const result = JSON.parse(await fs.readFile(target, 'utf8'));
      assert.equal(result.completed, !test.blocked);
      assert.equal(result.records.length, 1);
      assert.deepEqual(Buffer.from(result.records[0].body_base64, 'base64'), bytes);
      assert.equal(result.records[0].record_id, htmlSources[test.start - 1].record_id);
      assert.equal(result.records[0].url, htmlSources[test.start - 1].html_urls[0]);
      assert.equal(requests.length, test.blocked ? 2 : 1);
      assert.equal(result.total_sources, 170);
      if (test.blocked) {
        assert.match(result.stop_reason, /Access\/verification response at source 2/);
        assert.equal(download.suggestedFilename(), 'nas-html-sources.json');
      } else {
        assert.equal(download.suggestedFilename(), 'nas-html-sources-from-170.json');
      }
      await page.close();
      console.log(`PASS: ${test.name}`);
    }
  } finally {
    await browser.close();
    await fs.rm(directory, {recursive: true, force: true});
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
