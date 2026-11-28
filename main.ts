// The World in One Day - Saturday 28 November 2026.
// Node 22, standard library only. The finished front page is committed
// beside this file as entry.png; this program only moves that file into
// the directory the grader reads, so the judged bytes are exactly the
// bytes this repository holds. It never touches the network, and it
// refuses to run if the picture is missing or over the 1 MiB gate cap.

import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";

const source = new URL("./entry.png", import.meta.url);
if (!existsSync(source)) {
  throw new Error("entry.png is missing from the repository root");
}
const bytes = statSync(source).size;
if (bytes > 1048576) {
  throw new Error(`entry.png is ${bytes} bytes, over the 1 MiB gate cap`);
}
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outputDir, { recursive: true });
copyFileSync(source, join(outputDir, "entry.png"));
