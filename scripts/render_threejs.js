const puppeteer = require('puppeteer-core')
const fs = require('fs')
const path = require('path')

async function main() {
  const [outputDir, frameCountArg, fpsArg] = process.argv.slice(2)
  const frameCount = Number(frameCountArg || 900)
  const fps = Number(fpsArg || 30)
  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: true,
    args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--disable-dev-shm-usage']
  })
  const page = await browser.newPage()
  await page.setViewport({ width: 1280, height: 720, deviceScaleFactor: 1 })
  await page.goto('http://127.0.0.1:5173/render.html', { waitUntil: 'networkidle0' })
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => resolve())))
  fs.mkdirSync(outputDir, { recursive: true })
  for (let i = 0; i < frameCount; i++) {
    const time = i / fps
    await page.evaluate(t => window.setRenderTime(t), time)
    await page.screenshot({ path: path.join(outputDir, `frame_${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 88 })
  }
  await browser.close()
  console.log(JSON.stringify({ outputDir, frameCount, fps }))
}
main().catch(error => { console.error(error.stack || error); process.exit(1) })
