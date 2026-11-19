// Deterministic frame renderer: headless Chrome over CDP → ffmpeg.
// node render.mjs video <out.mp4> [--fps 60] [--sub 1] [--scale 1] [--from 0] [--to DURATION]
// node render.mjs stills <dir> t1,t2,... [--scale 1]
// Add --vertical for the 9:16 cut. Needs google-chrome and ffmpeg on PATH; Node 22+ (global WebSocket).
import { spawn } from 'node:child_process'
import { mkdirSync, mkdtempSync, readFileSync, existsSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = dirname(fileURLToPath(import.meta.url))
const [mode, target, list] = process.argv.slice(2)
const opt = (name, def) => {
  const i = process.argv.indexOf(`--${name}`)
  return i > 0 ? Number(process.argv[i + 1]) : def
}
const scale = opt('scale', 1)
const vertical = process.argv.includes('--vertical')
const query = new URLSearchParams({
  ...(vertical ? { format: 'vertical' } : {}),
}).toString()
const [width, height] = vertical ? [1080, 1920] : [1920, 1080]

// A throwaway profile, so the run never touches the user's own Chrome.
const profile = mkdtempSync(join(tmpdir(), 'yt-promo-'))
const chrome = spawn('google-chrome', [
  '--headless=new', `--user-data-dir=${profile}`, '--remote-debugging-port=0',
  '--hide-scrollbars', '--force-device-scale-factor=1', '--no-first-run',
  '--disable-gpu-vsync', '--allow-file-access-from-files', 'about:blank',
], { stdio: ['ignore', 'ignore', 'ignore'], detached: true })
// Chrome's helper processes outlive the parent, so the whole group goes, and the
// profile is removed only once it has exited.
const killChrome = () => { try { process.kill(-chrome.pid, 'SIGKILL') } catch {} }
const chromeExited = new Promise((r) => chrome.once('exit', r))
async function cleanUp() {
  killChrome()
  await chromeExited
  await new Promise((r) => setTimeout(r, 200))
  rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 })
}
process.on('exit', killChrome)

async function main() {
  const portFile = join(profile, 'DevToolsActivePort')
  for (let i = 0; i < 100 && !existsSync(portFile); i++) await new Promise((r) => setTimeout(r, 100))
  const port = readFileSync(portFile, 'utf8').split('\n')[0]
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
  const page = targets.find((t) => t.type === 'page')
  const ws = new WebSocket(page.webSocketDebuggerUrl)
  await new Promise((r) => ws.addEventListener('open', r, { once: true }))
  let id = 0
  const pending = new Map()
  const waiters = []
  ws.addEventListener('message', (e) => {
    const msg = JSON.parse(e.data)
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id)
      pending.delete(msg.id)
      msg.error ? reject(new Error(JSON.stringify(msg.error))) : resolve(msg.result)
    } else if (msg.method) {
      for (const w of waiters) if (w.method === msg.method) w.resolve(msg.params)
    }
  })
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const n = ++id
    pending.set(n, { resolve, reject })
    ws.send(JSON.stringify({ id: n, method, params }))
  })
  const once = (method) => new Promise((resolve) => waiters.push({ method, resolve }))
  const evaluate = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text)
    return r.result.value
  }

  await send('Page.enable')
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: scale, mobile: false })
  const loaded = once('Page.loadEventFired')
  await send('Page.navigate', { url: `file://${join(HERE, 'index.html')}${query ? `?${query}` : ''}` })
  await loaded
  await evaluate('window.ready')
  const duration = await evaluate('window.DURATION')
  const cover = await evaluate('window.COVER')

  const frame = async (t) => {
    await evaluate(`new Promise((r) => { seek(${t}); requestAnimationFrame(() => requestAnimationFrame(() => r(true))) })`)
    const { data } = await send('Page.captureScreenshot', { format: 'png', fromSurface: true, captureBeyondViewport: false })
    return Buffer.from(data, 'base64')
  }

  if (mode === 'stills') {
    mkdirSync(target, { recursive: true })
    for (const t of list.split(',').map(Number)) writeFileSync(join(target, `t${t.toFixed(2)}.png`), await frame(t))
    return
  }

  const fps = opt('fps', 60), sub = opt('sub', 1)
  const from = opt('from', 0), to = opt('to', duration)
  const rate = fps * sub
  const frames = Math.round((to - from) * fps)
  const count = frames * sub
  // 180° shutter: sub-frames spread over half a frame interval, centred on the frame time.
  const shutter = 0.5
  const vf = [
    // tmix frame n averages n-sub+1..n, so keep the last sub-frame of each group.
    ...(sub > 1 ? [`tmix=frames=${sub}`, `select='eq(mod(n\\,${sub})\\,${sub - 1})'`, `setpts=N/(${fps}*TB)`] : []),
    'scale=out_color_matrix=bt709:flags=lanczos', 'format=yuv420p',
  ].join(',')
  const ff = spawn('ffmpeg', [
    '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(rate), '-i', '-',
    '-vf', vf, '-r', String(fps),
    '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-movflags', '+faststart', '-an', target,
  ], { stdio: ['pipe', 'inherit', 'inherit'] })
  const started = Date.now()
  for (let i = 0; i < count; i++) {
    const j = Math.floor(i / sub), k = i % sub
    const offset = sub > 1 ? (k / (sub - 1) - 0.5) * shutter / fps : 0
    // Frame 0 is the cover: players and previews show it as the thumbnail.
    const png = await frame(from === 0 && j === 0 ? cover : Math.max(0, from + j / fps + offset))
    if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once('drain', r))
    if (i % 120 === 0) process.stderr.write(`\r${i}/${count} ${((Date.now() - started) / 1000).toFixed(0)}s`)
  }
  ff.stdin.end()
  await new Promise((r) => ff.on('close', r))
  process.stderr.write(`\rdone ${count} frames in ${((Date.now() - started) / 1000).toFixed(0)}s\n`)
}

main().then(
  () => cleanUp().then(() => process.exit(0)),
  (e) => { console.error(e); cleanUp().then(() => process.exit(1)) },
)
