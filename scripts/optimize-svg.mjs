import { readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { optimize } from "svgo";

const [input, output] = process.argv.slice(2);

if (!input || !output) {
  console.error("Usage: npm run svg:optimize -- <input.svg> <output.svg>");
  process.exit(2);
}

const sourcePath = resolve(input);
const outputPath = resolve(output);
if (sourcePath === outputPath) {
  throw new Error("Input and output must be different paths.");
}

const source = await readFile(sourcePath, "utf8");
const result = optimize(source, {
  path: sourcePath,
  multipass: true,
  plugins: [
    {
      name: "preset-default",
      params: {
        overrides: {
          cleanupIds: false,
          removeDesc: false,
          removeTitle: false,
        },
      },
    },
  ],
});

await writeFile(outputPath, result.data, "utf8");
console.log(`Optimized SVG written to ${outputPath}`);
