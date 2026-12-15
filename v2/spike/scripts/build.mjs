import { createHash } from "node:crypto";
// 建置兩個驗證頁面到 dist/：
//   dist/spike-size.html   驗證 1：檔案大小與開啟速度（內嵌四科規模的假資料）
//   dist/spike-tools.html  驗證 2：儲存、隔離、離線、寫字板、語音、相容、備份、hash
// 用法：npm run build（需先 npm run fetch-font 下載字型）
import { build } from "esbuild";
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync, existsSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const FONT = join(ROOT, "fonts", "TW-Kai.ttf");
const DIST = join(ROOT, "dist");
const TMP = mkdtempSync(join(tmpdir(), "spike-"));

if (!existsSync(FONT)) {
  console.error("找不到 fonts/TW-Kai.ttf，請先執行 npm run fetch-font");
  process.exit(1);
}
mkdirSync(DIST, { recursive: true });

let commit = "dev";
try { commit = execFileSync("git", ["rev-parse", "--short", "HEAD"], { cwd: ROOT, stdio: ["ignore", "pipe", "ignore"] }).toString().trim(); } catch { /* 非 git 環境 */ }
const time = new Date().toLocaleString("sv-SE", { timeZone: "Asia/Taipei" }).slice(0, 16);
const CSS = readFileSync(join(ROOT, "src/shared/base.css"), "utf8");

// ---- 假資料：模擬正式版規模（約 3,000 字、1,500 題）----
function rng(seed) {
  let s = seed >>> 0;
  return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 2 ** 32; };
}
function big5Level1() {
  const dec = new TextDecoder("big5");
  const out = [];
  for (let hi = 0xa4; hi <= 0xc6; hi++) {
    for (const [a, b] of [[0x40, 0x7e], [0xa1, 0xfe]]) {
      for (let lo = a; lo <= b; lo++) {
        if (hi === 0xc6 && lo > 0x7e) break;
        const ch = dec.decode(new Uint8Array([hi, lo]));
        if (ch.length === 1 && ch !== "�") out.push(ch);
      }
    }
  }
  return out;
}
function fakeContent() {
  const r = rng(115);
  const pool = big5Level1();
  for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
  const chars = pool.slice(0, 3000);
  const pick = () => chars[Math.floor(r() * chars.length)];
  const str = (n) => Array.from({ length: n }, pick).join("");
  const bpmf = "ㄅㄆㄇㄈㄉㄊㄋㄌㄍㄎㄏㄐㄑㄒㄓㄔㄕㄖㄗㄘㄙㄧㄨㄩㄚㄛㄜㄝㄞㄟㄠㄡㄢㄣㄤㄥㄦ";
  const tones = ["", "ˊ", "ˇ", "ˋ"];
  const zy = () => bpmf[Math.floor(r() * 21)] + bpmf[21 + Math.floor(r() * 16)] + tones[Math.floor(r() * 4)];
  const subjects = ["guoyu", "guoyu", "ziran", "shehui"];
  const questions = [];
  for (let i = 0; i < 1500; i++) {
    const grade = i % 3 === 0 ? 1 : 3;
    const answer = pick();
    const len = 8 + Math.floor(r() * 10);
    questions.push({
      id: `xx.115-1.fk-g${grade}.u${(i % 12) + 1}.q-${i}`,
      type: "single-choice",
      grade,
      subject: grade === 1 ? "guoyu" : subjects[i % 4],
      prompt: str(len) + "＿" + str(3) + "。",
      zhuyin: Array.from({ length: len + 4 }, zy).join(" "),
      options: [answer, pick(), pick(), pick()],
      answer: 0,
      explanation: str(20 + Math.floor(r() * 20)) + "。",
    });
  }
  // 確保 3,000 字全部出現在頁面上（字型子集才會真的包含 3,000 字）
  return {
    ok: true,
    note: "程式產生的假資料，只用來模擬檔案大小",
    allChars: chars.join(""),
    kids: [
      { id: "kid-a", face: "🐣", grade: "一年級", gradeNo: 1 },
      { id: "kid-b", face: "🦊", grade: "三年級", gradeNo: 3 },
    ],
    questions,
  };
}

async function bundle(entry) {
  const r = await build({
    entryPoints: [join(ROOT, entry)],
    bundle: true,
    format: "iife",
    target: "es2020",
    minify: true,
    write: false,
    charset: "utf8",
    legalComments: "none",
  });
  return r.outputFiles[0].text;
}

function fontFace(text, name) {
  const charsFile = join(TMP, name + ".txt");
  const outFile = join(TMP, name + ".b64");
  writeFileSync(charsFile, text);
  const info = JSON.parse(execFileSync("python3", [join(ROOT, "scripts/font_subset.py"), FONT, charsFile, outFile]).toString());
  const b64 = readFileSync(outFile, "utf8");
  const face = `@font-face{font-family:"KaiSub";src:url(data:font/woff2;base64,${b64}) format("woff2");font-weight:400 700;font-style:normal;font-display:block}`;
  return { face, info };
}

function fill(html, map) {
  for (const [k, v] of Object.entries(map)) {
    if (!html.includes(k)) throw new Error("樣板缺少 " + k);
    html = html.split(k).join(v);
  }
  return html;
}

async function page({ name, shell, entry, content }) {
  const js = await bundle(entry);
  const tpl = readFileSync(join(ROOT, shell), "utf8").replace("</head>", locationHead + "</head>");
  const contentJson = content ? JSON.stringify(content).replace(/</g, "\\u003c") : null;
  const { face, info } = fontFace(tpl + CSS + js + (contentJson || ""), name);
  const buildInfo = { commit, time, fontChars: info.chars, fontBytes: info.woff2Bytes, bytes: 9999999999 };
  const script = `window.__BUILD__=${JSON.stringify(buildInfo)};\n${js}`;
  const map = { "/*__FONT_FACE__*/": face, "/*__CSS__*/": CSS, "/*__SCRIPT__*/": script.replace(/<\/script/gi, "<\\/script") };
  if (contentJson) map["/*__CONTENT__*/"] = contentJson;
  let html = fill(tpl, map);
  const bytes = Buffer.byteLength(html);
  html = html.replace('"bytes":9999999999', '"bytes":' + String(bytes).padStart(10, " "));
  const out = join(DIST, name + ".html");
  writeFileSync(out, html);
  const mb = (bytes / 1024 / 1024).toFixed(2);
  console.log(`[${name}] ${mb} MB；字型 ${info.chars} 字（woff2 ${(info.woff2Bytes / 1024 / 1024).toFixed(2)} MB）${info.missing ? "；缺字：" + info.missing : ""}`);
  return { name, bytes, fontChars: info.chars, fontBytes: info.woff2Bytes, missing: info.missing };
}

const locationHead = '<link rel="manifest" href="./app.webmanifest"><link rel="icon" href="./icon.svg"><script defer src="./pwa.js"></script>';
const report = [];
report.push(await page({ name: "spike-size", shell: "src/size/shell.html", entry: "src/size/main.js", content: fakeContent() }));
report.push(await page({ name: "spike-tools", shell: "src/tools/shell.html", entry: "src/tools/main.js" }));
writeFileSync(join(DIST, "build-report.json"), JSON.stringify({ commit, time, pages: report }, null, 2));

const manifest = {
  name: "米粒學堂｜技術驗證", short_name: "米粒驗證", lang: "zh-Hant",
  start_url: "./spike-size.html", scope: "./", display: "standalone",
  theme_color: "#15554c", background_color: "#ffffff",
  icons: [{src:"./icon.svg", sizes:"any", type:"image/svg+xml"}],
};
writeFileSync(join(DIST,"app.webmanifest"),JSON.stringify(manifest));
writeFileSync(join(DIST,"icon.svg"),'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#15554c"/><ellipse cx="50" cy="50" rx="22" ry="36" fill="#fff3cf" transform="rotate(35 50 50)"/></svg>');
writeFileSync(join(DIST,"pwa.js"),readFileSync(join(ROOT,"src/shared/pwa.js")));
const assets = ["spike-size.html","spike-tools.html","app.webmanifest","icon.svg","pwa.js"];
const worker = readFileSync(join(ROOT,"src/shared/sw.js"),"utf8");
const hash = createHash("sha256").update(worker).update(JSON.stringify(assets));
for (const file of assets) hash.update(readFileSync(join(DIST,file)));
writeFileSync(join(DIST,"sw.js"),worker.replace("__VERSION__",hash.digest("hex")).replace("__ASSETS__",JSON.stringify(assets)));
