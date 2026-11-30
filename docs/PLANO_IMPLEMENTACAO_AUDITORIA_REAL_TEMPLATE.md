# Plano de implementação — Auditoria real dos valores do template

## 1. Objetivo

Evoluir a aba **Configurações → Templates do Estudo** para que o operador consiga confrontar, no mesmo lugar:

- a regra teórica do template;
- a origem de cada valor;
- os operandos reais utilizados;
- a fórmula aplicada;
- o resultado real exibido no estudo financeiro;
- a unidade e o escopo do valor.

O exemplo deve sempre ser obtido do último estudo aprovado do template correspondente, por meio do snapshot imutável salvo no Histórico.

## 2. Regras de negócio preservadas

- Nenhuma fórmula do Motor 360 será alterada nesta melhoria.
- Nenhum cálculo do Estudo Financeiro será alterado apenas para documentá-lo.
- A aba Templates continuará somente leitura.
- O operador não poderá editar regra, fórmula, valor, status ou versão do template.
- Os dados não serão copiados para `/api/configuracoes` nem para uma segunda fonte de verdade.
- O snapshot aprovado será a fonte dos valores reais apresentados na auditoria.
- Estudos antigos sem os dados de auditoria serão identificados como inelegíveis, nunca preenchidos com dados fictícios.

## 3. Escopo funcional

Para cada valor variável apresentado em verde nas 12 etapas do estudo, a auditoria deverá informar:

1. Nome exibido ao cliente;
2. Etapa do estudo;
3. Chave técnica de auditoria;
4. Origem exata no código ou no Motor 360;
5. Fallback, quando existir;
6. Dados reais utilizados;
7. Fórmula em linguagem humana;
8. Demonstração numérica com os valores reais;
9. Resultado bruto;
10. Resultado formatado exibido;
11. Unidade;
12. Escopo: cota, grupo, cenário, consolidado ou média ponderada;
13. Função responsável;
14. Dependências de outras variáveis;
15. Indicação explícita de valor extraído, calculado ou estimado.

## 4. Fase 1 — Inventário das variáveis verdes

Antes de alterar o código, percorrer as 12 etapas reais do HTML e catalogar todos os valores variáveis, incluindo:

- cartas de crédito;
- crédito contratado;
- crédito líquido;
- parcelas inicial e pós-contemplação;
- prazos;
- lance embutido;
- lance manual;
- lance total;
- saldo devedor;
- taxa administrativa total;
- taxa administrativa anual;
- taxa administrativa em valor;
- fundo de reserva total;
- fundo de reserva anual;
- histórico, médias e projeções;
- datas e indexadores;
- perfis e indicadores calculados;
- valores por cenário sem embutido e com embutido;
- valores por cota.

Entrega: tabela versionada no repositório com etapa, rótulo visual, seletor ou função de origem e chave proposta.

Critério de aceite: nenhum valor variável verde relevante fica fora do inventário.

## 5. Fase 2 — Registro único de campos

Criar um registro único, por exemplo `STUDY_FIELD_REGISTRY`, contendo uma entrada por campo auditável:

```js
{
  key: "quadro_resumo.fundo_reserva_ano",
  etapa: 4,
  label: "Fundo de Reserva ao Ano",
  origin: "item.fundo_reserva ou item.fundo_reserva_ano",
  fallback: "fundo_reserva × 12 ÷ financialStudyRemainingTerm(item)",
  unit: "% a.a.",
  formula: "fundo total × 12 ÷ prazo restante",
  functionName: "financialStudyReserveAnnualRate",
  rounding: "duas casas na exibição; valor bruto preservado",
  scope: "grupo e média ponderada consolidada",
  dependencies: ["quadro_resumo.fundo_reserva_total", "quadro_resumo.prazo"]
}
```

Esse registro será usado para gerar a documentação teórica e validar a existência das funções e das chaves renderizadas.

Critério de aceite: não existir descrição manual divergente da implementação para um campo registrado.

## 6. Fase 3 — Marcação do estudo financeiro

Adicionar uma identificação técnica aos valores variáveis no HTML, por exemplo:

```html
<strong data-audit-key="quadro_resumo.taxa_adm_ano">1,07%</strong>
```

Regras:

- A identificação não dependerá da cor CSS.
- Campos iguais em significado usarão a mesma chave.
- Campos com escopos diferentes terão chaves diferentes.
- Cenários sem embutido e com embutido serão identificados separadamente.
- Cotas diferentes terão índice ou identificador próprio.

## 7. Fase 4 — Captura no snapshot aprovado

Durante `financialStudyApprovalSnapshot()`, registrar `audit_values` para os campos presentes no estudo:

```js
{
  "quadro_resumo.fundo_reserva_ano": {
    display: "0,1429%",
    value: 0.142857,
    inputs: {
      fundo_reserva_total: 2,
      prazo_restante: 168
    },
    source: "estimado:fundo_reserva × 12 ÷ prazo",
    formula: "2 × 12 ÷ 168",
    result: 0.142857,
    registry_version: "1.0"
  }
}
```

O snapshot deverá preservar:

- valor bruto;
- texto exibido;
- operandos;
- origem efetiva;
- fórmula aplicada;
- resultado;
- versão do registro;
- escopo;
- cenário e cota, quando aplicável.

O backend não recalculará valores. Ele apenas persistirá e devolverá a evidência gerada no momento da aprovação.

## 8. Fase 5 — Endpoint do último estudo por template

Generalizar o endpoint existente para aceitar o identificador completo do template:

```text
GET /api/financial-studies/latest?template_id=financial-study-itau-imovel-v1
```

Regras do endpoint:

- status obrigatório: aprovado;
- correspondência exata do `template_id`;
- ignorar snapshots sem `audit_values` quando a auditoria exigir dados reais;
- manter normalização de acentos;
- usar leitura agrupada e cache curto;
- diferenciar erro, carregamento e ausência de estudo;
- não executar consultas N+1 no frontend.

Resposta esperada:

```json
{
  "success": true,
  "study": {
    "id": "EF-1040112026-947E1B7EAE",
    "client_name": "Cliente de exemplo",
    "approved_at": "2026-11-30T...",
    "snapshot": {
      "template_id": "financial-study-itau-imovel-v1",
      "audit_values": {}
    }
  },
  "cached": false
}
```

## 9. Fase 6 — Apresentação na aba Configurações

Para cada etapa, mostrar uma tabela ou bloco responsivo com:

| Campo | Conteúdo |
|---|---|
| Valor no estudo | Rótulo e texto apresentado ao cliente |
| Valor real | Valor do último snapshot aprovado |
| Origem | Motor, cenário, campo ou entrada manual |
| Dados utilizados | Operandos reais |
| Como foi calculado | Fórmula com substituição numérica |
| Resultado | Valor bruto e formatado |
| Função | Função responsável no código |
| Unidade e escopo | R$, %, % a.a., meses, cota, grupo ou consolidado |
| Status da origem | Extraído, calculado ou estimado |

Exemplo:

```text
Fundo de reserva anual
Origem: Motor 360 — fundo_reserva = 2%
Prazo utilizado: 168 meses
Cálculo: 2 × 12 ÷ 168 = 0,142857%
Exibição: 0,14%
Status: ESTIMADO
Função: financialStudyReserveAnnualRate(item)
```

Também devem ser explicadas divergências legítimas, como:

- prazo médio consolidado de 169 meses;
- prazo por grupo de 168 e 170 meses;
- prazo do sorteio geral derivado de prazo menos um mês;
- valor por cota diferente do consolidado;
- média ponderada diferente da média simples.

## 10. Estados da interface

Implementar estados distintos:

- **Carregando:** busca do último estudo em andamento;
- **Encontrado:** dados reais exibidos;
- **Vazio:** nenhum estudo elegível ou snapshot antigo sem `audit_values`;
- **Erro:** falha de API ou infraestrutura, com mensagem diferente de ausência;
- **Desatualizado:** indicar a versão do registro e a data do estudo.

Após aprovação de um novo estudo, a aba deverá mostrar o novo exemplo no próximo carregamento, respeitando o cache documentado na interface.

## 11. Testes obrigatórios

### Testes unitários

- normalização de Itaú e Imóvel;
- filtro por `template_id`;
- exclusão de automóvel do template de imóvel;
- exclusão de snapshot sem `audit_values`;
- fundo anual estimado;
- taxa anual estimada;
- prazo com todos os fallbacks;
- ponderação ignorando `null`;
- crédito líquido com e sem lance embutido;
- parcela pós-contemplação por cota;
- duas cotas no mesmo cenário com lances manuais diferentes.

### Testes de contrato

- toda `data-audit-key` renderizada existe no registro;
- toda função citada existe no código;
- cada entrada contém unidade, fórmula, origem e escopo;
- `display`, `value`, `inputs` e `formula` são coerentes.

### Testes de integração

- aprovação grava `audit_values` no snapshot;
- endpoint retorna o último estudo do template correto;
- erro de API não vira estado vazio;
- operador consegue ler sem editar;
- abertura de outras abas não dispara a consulta.

## 12. Ordem de execução

1. Produzir e revisar o inventário das variáveis verdes.
2. Definir e revisar o `STUDY_FIELD_REGISTRY`.
3. Marcar os valores no HTML sem alterar cálculos.
4. Capturar `audit_values` no snapshot.
5. Criar testes de contrato e fixtures reais anonimizadas.
6. Implementar endpoint por `template_id`.
7. Renderizar dados reais na aba Configurações.
8. Executar validação local completa.
9. Commitar e publicar em ambiente de homologação ou produção controlada.
10. Aprovar estudo real Itaú Imóveis após deploy.
11. Conferir os valores cota a cota entre estudo, snapshot e aba.
12. Só depois considerar a base pronta para a próxima administradora.

## 13. Critérios de aceite

- Todos os valores variáveis relevantes das 12 etapas possuem chave auditável.
- A aba apresenta teoria e evidência real do último estudo aprovado.
- Cada fórmula mostra os números reais usados.
- Valores extraídos diretamente do Motor são identificados como extraídos.
- Fallbacks são identificados como estimados.
- O operador consegue conferir soma, multiplicação, divisão, média ou regra de três.
- O snapshot é a única fonte dos valores reais exibidos.
- Estudos antigos sem auditoria são explicitamente sinalizados.
- Itaú Automóveis nunca aparece no template Itaú Imóveis.
- O layout permanece legível em 375 px.
- Não há edição de templates na interface.
- A suíte automatizada passa sem novas falhas.
- Um estudo real pós-deploy confirma a cadeia: estudo → snapshot → endpoint → aba.

## 14. Fora de escopo

- Alterar cálculos do Motor 360;
- alterar fórmulas comerciais do Itaú;
- criar editor de templates no frontend;
- copiar dados para configurações persistentes;
- iniciar templates de outras administradoras antes da validação do primeiro template;
- mascarar falhas antigas da suíte sem registrar o motivo.
