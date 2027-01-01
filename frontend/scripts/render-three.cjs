const puppeteer = require('puppeteer-core')
const fs = require('fs')
const path = require('path')

async function main() {
  const [outputDir, frameCountArg, fpsArg, startArg, planPathArg] = process.argv.slice(2)
  const frameCount = Number(frameCountArg || 900)
  const fps = Number(fpsArg || 30)
  const start = Number(startArg || 0)
  const browser = await puppeteer.launch({ executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', headless: true, args: ['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--disable-dev-shm-usage'] })
  const page = await browser.newPage()
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 })
  await page.goto('http://127.0.0.1:5173/render.html', { waitUntil: 'networkidle0', timeout: 60000 })
  if (planPathArg && fs.existsSync(planPathArg)) {
    const plan = JSON.parse(fs.readFileSync(planPathArg, 'utf8'))
    await page.evaluate(planData => window.loadRenderPlan(planData), plan)
  }
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => resolve())))
  fs.mkdirSync(outputDir, { recursive: true })
  for (let i = start; i < start + frameCount; i++) {
    await page.evaluate(t => window.setRenderTime(t), i / fps)
    await page.screenshot({ path: path.join(outputDir, `frame_${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 88 })
  }
  await browser.close()
  console.log(JSON.stringify({ outputDir, frameCount, fps, start }))
}
main().catch(error => { console.error(error.stack || error); process.exit(1) })
