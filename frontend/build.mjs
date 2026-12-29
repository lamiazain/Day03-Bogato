// Tiny build step so the frontend has a real dependency (esbuild) and a real
// "build" stage in its Dockerfile. It bundles + minifies main.js and copies
// the static assets into ./dist, which nginx then serves.
import { build } from "esbuild";
import { cpSync, mkdirSync } from "node:fs";

mkdirSync("dist", { recursive: true });

await build({
  entryPoints: ["src/main.js"],
  bundle: true,
  minify: true,
  outfile: "dist/main.js",
});

cpSync("src/index.html", "dist/index.html");
cpSync("src/styles.css", "dist/styles.css");

console.log("Frontend built into ./dist");
