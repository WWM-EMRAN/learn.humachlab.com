import { readdir, readFile, stat } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { optimize } from "svgo";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const stylesheets = ["assets/css/humachlearn.css", "assets/css/academy-fonts.css", "assets/css/preloader.css"];
const missing = [];
let localUrls = 0;

for (const stylesheet of stylesheets) {
  const cssPath = join(root, stylesheet);
  const css = await readFile(cssPath, "utf8");
  for (const match of css.matchAll(/url\(\s*(['"]?)(.*?)\1\s*\)/gi)) {
    const target = match[2].trim();
    if (!target || /^(?:data:|https?:|\/\/|#)/i.test(target)) continue;
    localUrls += 1;
    const assetPath = resolve(dirname(cssPath), target.split(/[?#]/, 1)[0]);
    try {
      await stat(assetPath);
    } catch {
      missing.push(`${target} (from ${stylesheet})`);
    }
  }
}

const fonts = [
  "assets/fonts/recursive-latin-wght-normal.woff2",
  "assets/fonts/recursive-latin-mono-normal.woff2",
  "assets/fonts/young-serif-400.ttf",
  "assets/fonts/inter-400.ttf",
  "assets/fonts/inter-500.ttf",
  "assets/fonts/inter-600.ttf",
  "assets/fonts/inter-700.ttf",
  "assets/fonts/fragment-mono-400.ttf",
];
for (const font of fonts) {
  try {
    await stat(join(root, font));
  } catch {
    missing.push(font);
  }
}

async function checkSvgs(directory) {
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const path = join(directory, entry.name);
    if (entry.isDirectory()) {
      await checkSvgs(path);
    } else if (entry.isFile() && entry.name.toLowerCase().endsWith(".svg")) {
      optimize(await readFile(path, "utf8"), { path });
    }
  }
}

await checkSvgs(join(root, "assets"));
if (missing.length) {
  console.error(`Missing assets:\n${missing.map((item) => `- ${item}`).join("\n")}`);
  process.exit(1);
}

console.log(`Checked ${localUrls} local CSS URLs, ${fonts.length} font files, and SVG assets.`);
