import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";

const source = fs.readFileSync("backend/static/js/app.js", "utf8");
const start = source.indexOf("function auditNumeric");
const end = source.indexOf("function registerRenderedAuditValue");
const context = {
  Intl,
  STUDY_FIELD_REGISTRY: [
    ["quadro_resumo.carta_credito", "Carta", "Motor", "Σ", "R$", "consolidado", "fn"],
    ["quadro_resumo.cota.parcela_pos", "Pós", "Calculado", "f", "R$", "cota", "fn"],
  ],
  escapeHtml: (value) => String(value).replaceAll('"', "&quot;"),
  formatMoney: (value) => `R$ ${Number(value).toLocaleString("pt-BR", { minimumFractionDigits: 2 })}`,
  formatPercent: (value) => `${(Number(value) * 100).toLocaleString("pt-BR", { maximumFractionDigits: 2 })}%`,
};
vm.createContext(context);
vm.runInContext(`${source.slice(start, end)}; globalThis.auditCell = auditCell; globalThis.auditIdFor = auditIdFor; globalThis.createAuditCollector = createAuditCollector;`, context);

const base = { key: "quadro_resumo.carta_credito", value: 1799.08, source: "Motor", formula: "x", status: "CALCULADO", inputs: { amount: 1799.08 } };
const cell = context.auditCell(base);
assert.equal(cell.display, "R$ 1.799,08");
assert.equal(cell.value, 1799.08);
assert.match(cell.attrs, /data-audit-id/);
assert.throws(() => context.auditCell({ ...base, value: "1799.08" }), /numérico/);
assert.throws(() => context.auditCell({ ...base, source: undefined }), /Metadados/);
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
const collector = context.createAuditCollector();
collector.mark(base);
assert.throws(() => collector.mark(base), /duplicado/);
