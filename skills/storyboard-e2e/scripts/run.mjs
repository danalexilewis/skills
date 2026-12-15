import { spawnSync } from "node:child_process";
import { readdir } from "node:fs/promises";
import { createRequire } from "node:module";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const [selector, ...options] = process.argv.slice(2);
if (!selector || selector.startsWith("-") || (options.length && (options.length !== 2 || options[0] !== "--renderer"))) {
  console.error("Usage: node run.mjs <spec-path> [--renderer <render.py>]");
  process.exit(2);
}

const requireProject = createRequire(resolve("package.json"));
const cli = requireProject.resolve("@playwright/test/cli");
const output = resolve("artifacts", "storyboards", new Date().toISOString().replaceAll(":", "-"));
const renderer = options[1]
  ? resolve(options[1])
  : fileURLToPath(new URL("../../storyboard/scripts/render.py", import.meta.url));

function run(executable, args, env = process.env) {
  const result = spawnSync(executable, args, { stdio: "inherit", env });
  if (result.error) throw result.error;
  if (result.status !== 0) process.exit(result.status ?? 1);
}

run(process.execPath, [cli, "test", selector, "--grep", "@storyboard", "--output", output], {
  ...process.env,
  STORYBOARD_CAPTURE: "1",
});
const manifests = (await readdir(output, { recursive: true }))
  .filter((file) => file.endsWith(join("storyboard", "manifest.json")))
  .sort();
if (!manifests.length) throw new Error("No storyboard manifests. Check the test tag and capture helper.");
for (const file of manifests) {
  const manifest = join(output, file);
  console.log(manifest);
  run(process.env.STORYBOARD_PYTHON ?? "python3", [renderer, manifest, join(dirname(manifest), "storyboard.png")]);
}
