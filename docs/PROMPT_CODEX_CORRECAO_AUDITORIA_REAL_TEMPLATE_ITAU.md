# Prompt para o Codex — Correção da auditoria real do Template Itaú Imóveis

## Contexto

A auditoria em produção do commit `e5b4a26` (estudo `EF-1043122026-1CC89E8682`, aprovado em 01/12/2026) reprovou a trilha de auditoria. **Os cálculos do estudo estão corretos e não devem ser alterados.** O que está errado é a evidência gravada:

- só 5 das 15 chaves do `STUDY_FIELD_REGISTRY` chegam ao snapshot;
- `audit_values[*].value` grava o texto exibido (`"R$ 265.518,00"`) e `inputs` vem `{}`;
- as 4 cotas usam a mesma chave e o snapshot guarda só a última;
- a aba Templates recalcula somas e médias a partir de `snapshot.groups`;
- a rota `/latest` não descarta estudos sem `audit_values`;
- a aprovação aceita página com JS antigo (o estudo de 30/11 17:45 foi gravado com `b924620` depois do deploy de `e5b4a26`).

## Regra de ouro

Foram adicionados ao repositório:

- `tests/test_template_audit_real_values.py`
- `tests/fixtures/itau_imovel_audit_ef1043.json`

A fixture reproduz byte a byte o estudo real EF-1043 e inclui uma variante com **duas cotas no mesmo cenário e lances manuais diferentes**. Hoje: **27 testes falham, 4 passam**.

**Sua tarefa é fazer os 31 passarem sem editar o arquivo de teste nem a fixture.** Se achar um teste objetivamente errado, pare e explique no PR, com evidência; não o enfraqueça, não o marque como `skip`/`xfail` e não crie atalho que só satisfaça o teste.

Os testes carregam `index.html` + `app.js` completos no Chrome headless (sem recortar funções) e exigem `playwright` (`pip install playwright`) e Chrome/Chromium (`CHROME_BIN` se não estiver no PATH). Em CI use `REQUIRE_AUDIT_BROWSER=1` para que a ausência do navegador falhe em vez de pular.

## Proibido

- Alterar qualquer fórmula do Motor 360 ou do Estudo Financeiro (`selectedCompositionScenarioMetrics`, `motor360ScenarioForSelectedCredit`, `calculatePostContemplationInstallment`, `weightedRate`, `chargeTotal`, `financialStudyRemainingTerm`, etc.).
- Criar uma segunda implementação de cálculo para a auditoria. O valor auditado tem de ser **a mesma variável** que gera o texto exibido.
- Deduzir a chave pelo rótulo visual depois do `innerHTML` (é a causa do bug atual).
- Editar os testes novos ou a fixture.

## Contrato (resumo — o docstring do teste é a fonte oficial)

**HTML:** cada valor variável recebe `data-audit-key` (chave base do registro) e `data-audit-id` (único):

| Escopo | `data-audit-id` |
|---|---|
| consolidado | `<key>` |
| cenário | `<key>:<cenário>` |
| cota | `<key>:<grupo>:<cenário>:<índice 1..n>` |
| perfil | `<key>:<perfil>` |

**`snapshot.audit_values`**, indexado por `data-audit-id`, cada entrada com: `key`, `display` (igual ao `textContent.trim()`), `value` (número; % como fração, `0.15` → `15%`; `null` só para "Não informado"), `unit`, `scope`, `status` ∈ {`EXTRAÍDO DO MOTOR`, `INFORMADO PELO OPERADOR`, `CALCULADO`, `ESTIMADO`}, `source`, `formula`, `formula_applied` (com os números reais), `inputs` (lista de `{name, value, unit, group, scenario, quota_index}`), `group`/`scenario`/`quota_index` nas instâncias por cota, `profile` nas de perfil, `registry_version`.

Para `quadro_resumo.cota.parcela_pos`, os operandos se chamam `saldo_devedor`, `parcela_inicial`, `lance_total`, `prazo`. As somas consolidadas (`carta_credito`, `lance_manual`, `lance_embutido`, `lance_total`, `parcela_inicial`) têm um operando por cota, com grupo, cenário e índice.

## Correções, na ordem

### 1. Registrar o valor no ponto em que é calculado (`backend/static/js/app.js`)

Crie um coletor por renderização, por exemplo:

```js
function createAuditCollector() {
  const values = {};
  return {
    values,
    mark(key, { id = key, value, display, inputs = [], status, formulaApplied, group = null, scenario = null, quotaIndex = null, profile = null }) {
      const definition = studyFieldDefinition(key); // lê STUDY_FIELD_REGISTRY
      values[id] = { key, display, value, unit: definition.unit, scope: definition.scope, status, source: definition.origin,
        formula: definition.formula, formula_applied: formulaApplied, inputs, group, scenario, quota_index: quotaIndex, profile,
        registry_version: STUDY_FIELD_REGISTRY_VERSION };
      return ` data-audit-key="${key}" data-audit-id="${escapeHtml(id)}"`;
    },
  };
}
```

Use `mark(...)` **dentro dos template literals** de `renderFinancialStudySummary()`, passando a mesma variável usada no texto. Exemplo para a célula da parcela pós por cota (hoje linha ~1975):

```js
`<td data-label="Parcela pós-contemplação"${audit.mark("quadro_resumo.cota.parcela_pos", {
  id: `quadro_resumo.cota.parcela_pos:${group}:${scenarioId}:${index + 1}`,
  value: installmentAfter, display: formatMoney(installmentAfter), status: "CALCULADO",
  inputs: [op("saldo_devedor", balance, "R$"), op("parcela_inicial", initialInstallment, "R$"), op("lance_total", ownBid + embeddedBid, "R$"), op("prazo", term, "meses")],
  formulaApplied: `(${balance} − ${initialInstallment} − ${ownBid + embeddedBid}) ÷ (${term} − 1)`,
  group, scenario: scenarioId, quotaIndex: index + 1,
})}>${formatMoney(installmentAfter)}</td>`
```

O `display` deve ser **a mesma expressão** que vai para o HTML. No fim da renderização, publique `audit.values` numa variável associada à renderização (veja o item 5).

### 2. Remover a marcação por rótulo

- `summaryMetric` (linha ~2006): o dicionário compara rótulos com espaços contra o texto sem espaços; só "Prazo" casa. Troque por um parâmetro explícito de chave e valor bruto.
- Pós-processamento das linhas ~2100–2101 (charge grid e `td[data-label="Disponível"]`, que não existe): remova e marque direto no template.
- `captureRenderedFinancialStudyAudit` (769–795): remova a cópia de `textContent` para `value`.
- `buildFinancialStudyAuditValues` (797–822): apague o corpo comentado e a função.

### 3. Completar o registro e a marcação da etapa 4

Inclua no `STUDY_FIELD_REGISTRY` e marque no HTML todas as chaves de `REQUIRED_KEYS` do teste:

- consolidado: carta, parcela inicial, prazo, taxa ADM ano/total/valor, fundo ano/total, lance embutido/manual/total, prazo do Sorteio Geral;
- por cota: carta contratada, crédito líquido, parcela inicial, parcela pós, lance manual/embutido/total, saldo, prazo;
- por perfil (Conservador/Moderado/Rápido/Urgente): percentual, recurso próprio, carta disponível, parcela reduzida, prazo.

Toda chave do registro precisa aparecer no HTML quando houver dado. Se uma chave não for exibida (ex.: `quadro_resumo.credito_liquido` consolidado), **remova-a do registro** ou exiba o valor. Não deixe chave fantasma.

O Sorteio Geral pode reutilizar chaves consolidadas com id próprio (ex.: `quadro_resumo.carta_credito:sorteio`), desde que o id seja único.

### 4. Status corretos

- `lance_manual` (consolidado e por cota): `INFORMADO PELO OPERADOR`.
- taxa ADM e fundo anual: `ESTIMADO` quando vierem de `total × 12 ÷ prazo`; `EXTRAÍDO DO MOTOR` quando vierem de `taxa_adm_ano`/`taxa_ano`/`fundo_reserva_ano`.
- taxa ADM e fundo total: `EXTRAÍDO DO MOTOR`.
- somas, médias, parcela pós e valor da taxa: `CALCULADO`.

### 5. Snapshot sem estado global solto

`financialStudyApprovalSnapshot()` deve usar os `audit_values` da **última renderização do mesmo estudo que está sendo aprovado**. Em `approveCurrentFinancialStudy()`, chame `renderFinancialStudySummary()` imediatamente antes de montar o snapshot e use o coletor retornado, não um objeto global mutável.

### 6. Trava de commit na aprovação

Em `approveCurrentFinancialStudy()`, antes do `apiPost("/financial-studies", ...)`, chame `apiGet("/health")` e compare `health.commit` com `investorState.buildIdentity.commit`. Se forem diferentes (ou se `buildIdentity.commit` estiver vazio), não envie e mostre: "Esta página está com uma versão antiga do sistema. Recarregue (Ctrl+F5) antes de aprovar." Use `apiGet("/health")`, que é o que o teste simula.

### 7. Aba Configurações → Templates do Estudo (`loadLatestItauStudyAudit`, linhas ~8345–8392)

- Remova `sum()` e `weighted()` e o bloco de resumo derivado de `snapshot.groups`. Tudo o que a aba mostrar como valor do estudo vem de `snapshot.audit_values`.
- Uma linha por entrada de `audit_values`, com `data-audit-id`, mostrando `display`, `status` salvo (não deduzido de `source`), `source`, `formula_applied`, operandos com grupo/cenário/cota/unidade, função, unidade e escopo.
- Linhas por cota exibem de forma legível o grupo, o cenário ("Sem embutido"/"Com embutido") e "Cota N".
- Remova a mensagem "estudo anterior à auditoria detalhada" para estudos que têm `audit_values`. Chave do registro ausente num snapshot novo é **erro do snapshot** e deve aparecer como tal.
- Estado de erro com botão "Tentar novamente" que refaz a consulta sem recarregar a página. Vazio e erro continuam com mensagens diferentes.
- A aba continua somente leitura: o único botão permitido é "Tentar novamente".

### 8. Rota `GET /api/financial-studies/latest` (`backend/main.py`, ~393)

Depois do filtro por `template_id`, descarte candidatos cujo `snapshot.audit_values` esteja ausente ou vazio. Mantenha: uma leitura agrupada, cache de 30 s, 503 para erro e `study: null` para vazio.

### 9. Versão e inventário

- Incremente a versão (`backend/config.py`, `index.html`, assets) para que cada commit publicado seja identificável na tela.
- Atualize `docs/INVENTARIO_VALORES_VERDES_TEMPLATE_ITAU.md`: liste só as chaves de fato renderizadas e marque as etapas 1–3 e 5–12 como **pendentes (fase 2)**. Hoje o documento afirma 15 chaves implementadas e só 5 existiam.

## Fora de escopo desta entrega (fase 2)

Chaves das etapas 1–3 e 5–12 (Simulação de Investimento, Melhores Consórcios, Contratação, Estratégias, Histórico, Projeção, Datas Limite). Fazem parte do critério final, mas entram em entrega separada, com testes próprios, depois que a etapa 4 estiver aprovada em produção.

## Validação obrigatória antes do commit

```text
pytest -q tests/test_template_audit_real_values.py          # 31 passed, 0 skipped
pytest -q tests/test_latest_study_filter.py tests/test_template_contract.py
node --check backend/static/js/app.js
npm run build:editor
pytest -q                                                    # registre: aprovados, as 64 falhas antigas, nenhuma nova
git diff --check
```

As 64 falhas antigas da suíte (as mesmas em `7ce4009`, `5187290` e `e5b4a26`) não fazem parte desta entrega, mas **nenhuma falha nova** é aceita.

## Entrega

1. Um commit por item lógico (1–2, 3–4, 5–6, 7, 8, 9), cada um com os testes verdes até ali.
2. No PR: saída real dos comandos acima, lista de chaves por `data-audit-id` para a fixture `real_ef1043` e confirmação de que nenhuma fórmula foi alterada (`git diff` das funções de cálculo vazio).
3. Depois do deploy, **recarregar a página com Ctrl+F5**, conferir que `GET /api/health` mostra o commit novo, aprovar um único estudo Itaú Imóveis e pedir a auditoria pós-produção. Não declarar concluído antes dela.
