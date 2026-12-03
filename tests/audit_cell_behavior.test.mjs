import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";

const source = fs.readFileSync("backend/static/js/app.js", "utf8");
const manifest = JSON.parse(fs.readFileSync("templates/manifests/financial-study-itau-imovel-v1.json", "utf8"));
const start = source.indexOf("function auditNumeric");
const end = source.indexOf("function registerRenderedAuditValue");
const context = {
  Intl,
  CREDICLASS_TEMPLATE_MANIFEST_FIELDS: manifest.fields.map((field) => [field.key, field.unit, field.scope, field.status, field.requires_inputs]),
  STUDY_FIELD_REGISTRY: manifest.fields.map((field) => [field.key, field.key, "manifest", "manifest", field.unit, field.scope, "manifest", field.status, field.requires_inputs]),
  escapeHtml: (value) => String(value).replaceAll('"', "&quot;"),
  formatMoney: (value) => `R$\u00a0${Number(value).toLocaleString("pt-BR", { minimumFractionDigits: 2 })}`,
  formatPercent: (value) => `${(Number(value) * 100).toLocaleString("pt-BR", { maximumFractionDigits: 2 })}%`,
};
vm.createContext(context);
vm.runInContext(`${source.slice(start, end)}; globalThis.auditCell = auditCell; globalThis.auditIdFor = auditIdFor; globalThis.createAuditCollector = createAuditCollector;`, context);

const base = { key: "quadro_resumo.carta_credito", value: 1799.08, source: "Motor", formula: "x", status: "CALCULADO", inputs: { amount: 1799.08 } };
const cell = context.auditCell(base);
assert.equal(cell.display, "R$\u00a01.799,08");
assert.equal(cell.value, 1799.08);
assert.match(cell.attrs, /data-audit-id/);
assert.throws(() => context.auditCell({ ...base, value: "1799.08" }), /numérico/);
assert.throws(() => context.auditCell({ ...base, source: undefined }), /Metadados/);
assert.throws(() => context.auditCell({ ...base, status: "EXTRAÍDO DO MOTOR" }), /Status divergente/);
assert.throws(() => context.auditCell({ ...base, inputs: [] }), /objeto/);
assert.throws(() => context.auditCell({ ...base, inputs: {} }), /Metadados/);
assert.throws(() => context.auditCell({ ...base, inputs: { amount: null } }), /Metadados/);
assert.throws(() => context.auditCell({ ...base, inputs: { amount: undefined } }), /Metadados/);
assert.throws(() => context.auditCell({ ...base, inputs: { amount: Number.NaN } }), /Metadados/);
assert.throws(() => context.auditCell({ ...base, inputs: { amount: "not-a-number" } }), /Metadados/);
assert.throws(() => context.auditCell({ ...base, key: "fora" }), /fora do manifesto/);
assert.throws(() => context.auditCell({ ...base, key: "quadro_resumo.cota.parcela_pos" }), /Contexto incompleto/);
const quota1 = context.auditCell({ ...base, key: "quadro_resumo.cota.parcela_pos", group: "40086", scenario: "without_embedded", quotaIndex: 1 });
const quota2 = context.auditCell({ ...base, key: "quadro_resumo.cota.parcela_pos", group: "40086", scenario: "without_embedded", quotaIndex: 2 });
assert.notEqual(quota1.id, quota2.id);
const protectedCell = context.auditCell({ ...base, metadata: { key: "fantasma", id: "fantasma", value: 2, display: "fantasma" } });
assert.equal(protectedCell.key, base.key);
assert.equal(protectedCell.value, base.value);
assert.notEqual(protectedCell.id, "fantasma");
assert.equal(protectedCell.display, "R$\u00a01.799,08");
const collector = context.createAuditCollector();
collector.mark(base);
assert.throws(() => collector.mark(base), /duplicado/);
