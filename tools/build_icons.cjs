// Draws icons/icon-*.png from icons/icon.svg. Needs Playwright: node tools/build_icons.cjs
const { chromium } = require("playwright");
const { readFileSync } = require("fs");
const { join } = require("path");

(async () => {
  const icons = join(__dirname, "..", "icons");
  const svg = readFileSync(join(icons, "icon.svg"), "utf8");
  const browser = await chromium.launch();
  for (const size of [180, 192, 512]) { // 180 is the iPhone's
    const page = await browser.newPage({ viewport: { width: size, height: size } });
    await page.setContent(`<style>body{margin:0}svg{display:block;width:100vw}</style>${svg}`);
    await page.screenshot({ path: join(icons, `icon-${size}.png`) });
  }
  await browser.close();
})();
