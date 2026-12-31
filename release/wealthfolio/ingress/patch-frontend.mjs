// Patch only checked-out upstream source; never modify a compiled/minified bundle.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";

const root = path.resolve(process.argv[2] || ".");
const pin = "60ce4477a90067bbe70ace3e4b3af031a171a3b8";
if (execFileSync("git", ["rev-parse", "HEAD"], { cwd: root, encoding: "utf8" }).trim() !== pin)
  throw new Error("Unexpected upstream commit");
const require = createRequire(path.join(root, "package.json"));
const ts = require("typescript");
const frontend = path.join(root, "apps/frontend");
const publicDir = path.join(frontend, "public");
const publicEntries = fs.readdirSync(publicDir, { withFileTypes: true });
const helperSource = `// HA wrapper source adaptation.
export function haIngressBase(): string {
  if (typeof window === "undefined") return "";
  return window.location.pathname.match(/^\\/api\\/hassio_ingress\\/[A-Za-z0-9_-]+(?=\\/|$)/)?.[0] ?? "";
}
export function haIngressPath(value: string): string {
  return haIngressBase() + value;
}
`;
function edit(rel, from, to) {
  const file = path.join(frontend, rel);
  const s = fs.readFileSync(file, "utf8");
  if (s.split(from).length !== 2) throw new Error("Unexpected source: " + rel);
  fs.writeFileSync(file, s.replace(from, to));
}
edit("vite.config.ts", "  envDir: \"../..\",", "  base: \"./\",\n  envDir: \"../..\",");
edit("src/routes.tsx", "<BrowserRouter useTransitions={false}>",
  "<BrowserRouter basename={haIngressBase() || \"/\"} useTransitions={false}>");
const routes = path.join(frontend, "src/routes.tsx");
fs.writeFileSync(routes, 'import { haIngressBase } from "./ha-ingress-path";\n' + fs.readFileSync(routes, "utf8"));
edit("src/lib/reload-application.ts", 'window.location.replace("/")', 'window.location.replace(haIngressPath("/"))');
const reload = path.join(frontend, "src/lib/reload-application.ts");
fs.writeFileSync(reload, 'import { haIngressPath } from "../ha-ingress-path";\n' + fs.readFileSync(reload, "utf8"));
edit("src/addons/iframe/addon-sandbox-assets.ts", "window.location.href,", "document.baseURI,");
const manifestPath = path.join(publicDir, "manifest.json");
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
manifest.id = "./";
manifest.start_url = "./";
manifest.scope = "./";
for (const icon of manifest.icons) icon.src = icon.src.replace(/^\//, "./");
fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
// Files under Vite public/ are copied unchanged; scope the pre-mount CSS assets too.
const splashPath = path.join(publicDir, "splash.css");
const splash = fs.readFileSync(splashPath, "utf8");
const logoUrl = 'url("/logo-gold.png")';
if (splash.split(logoUrl).length !== 3) throw new Error("Unexpected splash logo references");
if (!fs.existsSync(path.join(publicDir, "logo-gold.png"))) throw new Error("Missing splash logo");
fs.writeFileSync(splashPath, splash.replaceAll(logoUrl, 'url("./logo-gold.png")'));


function isScoped(value) {
  return /^\/api(?:\/|$)/.test(value) || publicEntries.some(e =>
    e.isDirectory() ? value.startsWith("/" + e.name + "/") : value === "/" + e.name);
}
const changed = [];
function walk(dir, helper) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) { if (!["test", "__tests__", "__fixtures__"].includes(entry.name)) walk(file, helper); continue; }
    if (!/\.[jt]sx?$/.test(entry.name) || /\.(test|spec|d)\.[jt]sx?$/.test(entry.name) || file === helper) continue;
    const source = fs.readFileSync(file, "utf8");
    const ast = ts.createSourceFile(file, source, ts.ScriptTarget.Latest, true);
    const edits = [];
    function visit(node) {
      const isLiteral = ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node);
      const isTemplate = ts.isTemplateExpression(node);
      const value = isLiteral ? node.text : isTemplate ? node.head.text : "";
      // Do not change type literals, module specifiers, property names or case labels.
      const parent = node.parent;
      const blocked = parent && (ts.isLiteralTypeNode(parent) || ts.isImportDeclaration(parent) ||
        ts.isExportDeclaration(parent) || ts.isPropertyAssignment(parent) && parent.name === node ||
        ts.isCaseClause(parent) && parent.expression === node);
      if ((isLiteral || isTemplate) && isScoped(value) && !blocked) {
        const original = node.getText(ast);
        const expr = "haIngressScoped(" + original + ")";
        edits.push([node.getStart(ast), node.end,
          parent && ts.isJsxAttribute(parent) ? "{haIngressScoped(" + JSON.stringify(value) + ")}" : expr]);
        return;
      }
      ts.forEachChild(node, visit);
    }
    visit(ast);
    if (!edits.length) continue;
    if (/\bhaIngressScoped\b/.test(source)) throw new Error("Unexpected name collision " + file);
    let rel = path.relative(path.dirname(file), helper).replaceAll(path.sep, "/").replace(/\.ts$/, "");
    if (!rel.startsWith(".")) rel = "./" + rel;
    let result = source;
    for (const [start, end, replacement] of edits.sort((a,b)=>b[0]-a[0]))
      result = result.slice(0,start) + replacement + result.slice(end);
    result = "import { haIngressPath as haIngressScoped } from " + JSON.stringify(rel) + ";\n" + result;
    fs.writeFileSync(file, result);
    changed.push([path.relative(root,file), edits.length]);
  }
}
// Each workspace compiles independently, so imports must remain under its own rootDir.
for (const dir of ["apps/frontend/src", "packages/ui/src", "packages/addon-sdk/src"]) {
  const sourceRoot = path.join(root, dir);
  const localHelper = path.join(sourceRoot, "ha-ingress-path.ts");
  if (fs.existsSync(localHelper)) throw new Error("Unexpected existing helper " + localHelper);
  fs.writeFileSync(localHelper, helperSource);
  walk(sourceRoot, localHelper);
}
for (const required of ["apps/frontend/src/adapters/web/core.ts", "apps/frontend/src/context/auth-context.tsx",
  "apps/frontend/src/features/profiles/api.ts"]) {
  if (!changed.some(([file])=>file===required)) throw new Error("Required URL migration missing: " + required);
}
console.log(JSON.stringify({ patched: changed }, null, 2));
