import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const manifestPath = path.join(root, "templates/manifests/financial-study-itau-imovel-v1.json");
const outputPath = path.join(root, "backend/static/js/template-manifest-itau-imovel-v1.js");
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
const fields = manifest.fields.map(({ key, unit, scope, status, requires_inputs }) => [key, unit, scope, status, requires_inputs]);
const lines = fields.map((field) => `  ${JSON.stringify(field, ensureAsciiReplaced, 0)}`).join(",\n");
const content = `// Gerado a partir de templates/manifests/financial-study-itau-imovel-v1.json.\n// Não editar manualmente: execute node scripts/build-template-manifest.mjs.\nwindow.CREDICLASS_TEMPLATE_MANIFEST_FIELDS = [\n${lines}\n];\n`;
fs.writeFileSync(outputPath, content, "utf8");

function ensureAsciiReplaced(_key, value) {
  return value;
}
