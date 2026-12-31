import { test, expect } from '@playwright/test';

test('homepage switches the header, results, and note links and remembers the language', async ({ page }) => {
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  await page.goto('./');
  const picker = page.locator('#language');
  await expect(picker).toBeEnabled();
  await picker.selectOption('zh-CN');
  await expect(page.locator('html')).toHaveAttribute('lang', 'zh-CN');
  await expect(page.locator('[data-i18n="research.nav.results"]')).toHaveText('研究结果');
  await expect(page.locator('#research-app')).toBeVisible();
  await expect(page.locator('[data-note-slug="daily"]')).toHaveAttribute('href', /\/zh-CN\/research\/daily\/$/);
  await page.reload();
  await expect(picker).toHaveValue('zh-CN');
  await picker.selectOption('en');
  await expect(page.locator('html')).toHaveAttribute('lang', 'en');
  expect(errors).toEqual([]);
});

for (const slug of ['daily', 'stability', 'models', 'guarded', 'numeric', 'turnover']) {
  test(`${slug}: the top selector matches the current note and switches both ways`, async ({ page }) => {
    await page.goto(`zh-CN/research/${slug}/`);
    const picker = page.locator('#language');
    await expect(picker).toHaveValue('zh-CN');
    await expect(page.locator('main a').filter({ hasText: /^(English|简体中文)$/ })).toHaveCount(0);
    await picker.selectOption('en');
    await expect(page).toHaveURL(new RegExp(`/ai-stock-picker/research/${slug}/$`));
    await expect(page.locator('html')).toHaveAttribute('lang', 'en');
    await expect(picker).toHaveValue('en');
    await picker.selectOption('zh-CN');
    await expect(page).toHaveURL(new RegExp(`/ai-stock-picker/zh-CN/research/${slug}/$`));
    await expect(page.locator('html')).toHaveAttribute('lang', 'zh-CN');
    await page.locator('.brand').click();
    await expect(page.locator('html')).toHaveAttribute('lang', 'zh-CN');
  });
}

test('language switching remains usable when browser storage is blocked', async ({ page }) => {
  await page.addInitScript(() => {
    Storage.prototype.getItem = Storage.prototype.setItem = () => { throw new DOMException('Blocked', 'SecurityError'); };
  });
  await page.goto('./');
  await expect(page.locator('#language')).toBeEnabled();
  await page.locator('#language').selectOption('zh-CN');
  await expect(page.locator('html')).toHaveAttribute('lang', 'zh-CN');
  await page.locator('[data-note-slug="daily"]').click();
  await expect(page.locator('#language')).toHaveValue('zh-CN');
  await page.locator('#language').selectOption('en');
  await expect(page.locator('html')).toHaveAttribute('lang', 'en');
});

test('tool page uses the same saved language and switches through its top selector', async ({ page }) => {
  await page.goto('./');
  await expect(page.locator('#language')).toBeEnabled();
  await page.locator('#language').selectOption('zh-CN');
  await page.goto('tool.html');
  await expect(page.locator('html')).toHaveAttribute('lang', 'zh-CN');
  await expect(page.locator('#language')).toHaveValue('zh-CN');
  await page.locator('#language').selectOption('en');
  await expect(page.locator('html')).toHaveAttribute('lang', 'en');
});

test('missing Chinese catalog falls back to an operable English page', async ({ page }) => {
  await page.route('**/locales/zh-CN.json', (route) => route.fulfill({ status: 404, body: 'Not found' }));
  await page.goto('./');
  await expect(page.locator('#language')).toBeEnabled();
  await page.locator('#language').selectOption('zh-CN');
  await expect(page.locator('#language')).toHaveValue('en');
  await expect(page.locator('html')).toHaveAttribute('lang', 'en');
});

test('a note enables its selector only after the navigation handler is ready', async ({ page }) => {
  let release;
  const scriptsReady = new Promise((resolve) => { release = resolve; });
  await page.route('**/note.js', async (route) => {
    await scriptsReady;
    await route.continue();
  });
  try {
    await page.goto('zh-CN/research/daily/', { waitUntil: 'commit' });
    await expect(page.locator('#language')).toBeDisabled();
  } finally {
    release();
  }
  await expect(page.locator('#language')).toBeEnabled();
  await page.locator('#language').selectOption('en');
  await expect(page).toHaveURL(/\/ai-stock-picker\/research\/daily\/$/);
});

test('the bilingual lead and bars match the reviewed snapshot on mobile', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 720 });
  await page.goto('./');
  const { studies: { stability } } = await (await page.request.get('data/research.json')).json();
  const { passed, calls, required, days } = stability;
  for (const locale of ['en', 'zh-CN']) {
    await page.selectOption('#language', locale);
    await expect(page.locator('html')).toHaveAttribute('lang', locale);
    await expect(page.locator('.spread h1')).toContainText(String(passed));
    await expect(page.locator('.spread h1')).toContainText(String(calls));
    await expect(page.locator('.intro')).toContainText(String(required));
    await expect(page.locator('.intro')).toContainText(String(days));
    await expect(page.locator('.plate figcaption')).toContainText(locale === 'en' ? /return/i : '收益');
    await expect(page.locator('.spread')).not.toContainText(/\{\w+\}/);
    await expect(page.locator('.measure strong')).toHaveText([passed, required].map(n => `${n} / ${calls}`));
    await expect(page.locator('#notes a')).toHaveCount(6);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  }
});

test('ink hatching preserves the reviewed bar lengths and the zero baseline', async ({ page }) => {
  await page.goto('./');
  await expect(page.locator('#research-app')).toBeVisible();
  for (const width of [1280, 320]) {
    await page.setViewportSize({ width, height: 900 });
    const bars = await page.locator('.measure .ink-fill, .bar-track .bar-fill').evaluateAll(nodes =>
      nodes.map(node => {
        const style = getComputedStyle(node);
        const track = node.parentElement.getBoundingClientRect();
        const fill = node.getBoundingClientRect();
        return {
          ink: style.backgroundImage.includes('repeating-linear-gradient'),
          length: fill.width,
          expected: track.width * parseFloat(style.getPropertyValue('--width')) / 100,
          offset: node.parentElement.classList.contains('negative') ? track.right - fill.right : fill.left - track.left,
        };
      }));
    await expect(page.locator('.measure .ink-fill')).toHaveCount(2);
    expect(bars.length).toBeGreaterThan(2);
    for (const bar of bars) {
      expect(bar.ink).toBe(true);
      expect(Math.abs(bar.offset)).toBeLessThan(0.1);
      expect(Math.abs(bar.length - bar.expected)).toBeLessThan(0.1);
    }
  }
});

test('the English lead and its meaning survive a script failure', async ({ browser, baseURL }) => {
  const offline = await browser.newPage({ baseURL, javaScriptEnabled: false });
  const online = await browser.newPage({ baseURL });
  try {
    await offline.goto('./');
    await online.goto('./');
    await expect(online.locator('#research-app')).toBeVisible();
    for (const selector of ['.spread h1', '.intro', '.plate figcaption', '.footer p']) {
      await expect(offline.locator(selector)).toHaveText(await online.locator(selector).innerText());
    }
    await expect(offline.locator('#fallback')).toBeVisible();
  } finally {
    await offline.close();
    await online.close();
  }
});
