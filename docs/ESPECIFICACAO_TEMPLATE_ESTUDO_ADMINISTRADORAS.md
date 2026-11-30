# Especificação do Template do Estudo por Administradora

## Documento balizador da implementação

**Status:** Especificação aprovada para orientar o desenvolvimento futuro  
**Escopo:** Motor 360, Estudo Financeiro, histórico, compartilhamento e PDF  
**Decisão arquitetural:** Template visual comum com políticas comerciais e de cálculo versionadas  
**Última atualização:** 30/11/2026

## 1. Propósito

Este documento consolida a definição funcional, estratégica e técnica para evoluir o CrediClass de um Estudo Financeiro único para um modelo capaz de aplicar regras específicas de cada administradora, sem duplicar desnecessariamente as 12 etapas do documento.

Ele deve ser consultado antes de qualquer alteração relacionada a:

- seleção de administradora no Motor 360;
- cálculo de crédito, lance, parcela e saldo;
- montagem do Quadro Resumo;
- renderização do Estudo Financeiro;
- salvamento no Histórico de Estudos;
- estudo compartilhado;
- geração de PDF;
- regras comerciais de imóveis, automóveis e construção.

Este documento é a referência principal do trabalho. Se uma implementação futura divergir dele, a divergência deve ser registrada e aprovada antes de alterar o código.

## 2. Decisão principal

O sistema não deve criar seis cópias independentes das 12 etapas.

A solução aprovada é:

> **Um Template Financeiro Visual Base, reutilizado por todas as administradoras, combinado com uma Política Comercial e de Cálculo específica para cada administradora e finalidade do bem.**

Em termos práticos:

```text
Template visual comum
    + Política da administradora
    + Tipo de bem ou finalidade
    + Versão da política
    = Estudo Financeiro específico
```

O operador poderá perceber o resultado como “Template Itaú”, “Template CNP” ou “Template Porto”, mas tecnicamente o sistema reutilizará a mesma estrutura visual e substituirá as regras que realmente variam.

## 3. Contexto operacional

O operador trabalha no Motor 360 selecionando uma administradora e grupos compatíveis. Depois avança para o Estudo Financeiro. A seleção não deve misturar grupos de administradoras diferentes.

O fluxo de negócio é:

```text
Perfil do Cliente
    ↓
Motor 360
    ↓
Selecionar uma administradora
    ↓
Selecionar grupos e cenários
    ↓
Avançar para o Estudo Financeiro
    ↓
Resolver política comercial
    ↓
Calcular os cenários
    ↓
Montar o Quadro Resumo
    ↓
Renderizar as 12 etapas do Template
    ↓
Aprovar e salvar snapshot imutável
    ↓
Histórico, compartilhamento e PDF
```

O operador precisa de uma política específica porque as administradoras podem divergir em regras como:

- base de cálculo do lance: crédito ou saldo devedor;
- percentual de lance fixo;
- modalidades de lance permitidas;
- limite de lance embutido;
- tratamento do lance embutido no crédito líquido;
- percentual de parcela reduzida;
- reajuste da carta ou da parcela;
- liberação do saldo;
- utilização para imóveis, automóveis ou construção;
- restrições de aquisição e garantias.

## 4. Definição oficial de Template

No projeto, **Template do Estudo** é a soma das 12 etapas abaixo, na ordem indicada:

1. **ESTUDO FINANCEIRO**
2. **SIMULAÇÃO DE INVESTIMENTO**
3. **SIMULAÇÃO DOS MELHORES CONSÓRCIOS**
4. **QUADRO RESUMO**
5. **ESPECIALISTAS EM TODA JORNADA**
6. **PRINCIPAIS BENEFÍCIOS**
7. **CONTRATAÇÃO**
8. **ESTRATÉGIAS DE CONTEMPLAÇÃO**
9. **HISTÓRICO DE LANCES CONTEMPLADOS**
10. **PROJEÇÃO DE CONTEMPLAÇÃO**
11. **DATAS LIMITES PARA ADESÃO**
12. **CONSIDERAÇÕES IMPORTANTES**

A estrutura oficial está declarada em `backend/static/index.html`, nas seções identificadas por `data-study-part="1"` até `data-study-part="12"`.

### 4.1 Regra de identidade

As 12 etapas são a estrutura do Template. Uma política de cálculo não é uma etapa e não substitui o Template. Ela é uma dependência utilizada por algumas etapas.

```text
Template = estrutura visual e editorial das 12 etapas
Política = regras comerciais e fórmulas da administradora
Estudo = Template + Política + dados do Motor 360 + perfil do cliente
```

### 4.2 Etapas comuns e pontos variáveis

A estrutura inicial será igual para todas as administradoras. As variações serão absorvidas por dados e políticas, principalmente nas etapas:

- **3. Simulação dos Melhores Consórcios:** condições comerciais aplicáveis;
- **4. Quadro Resumo:** composição consolidada e resultados financeiros;
- **6. Principais Benefícios:** conteúdo informativo por administradora;
- **7. Contratação:** regras de utilização, liberação e restrições;
- **8. Estratégias de Contemplação:** modalidades permitidas;
- **10. Projeção de Contemplação:** base do lance e regras de projeção;
- **11. Datas Limites para Adesão:** regras e agenda operacional;
- **12. Considerações Importantes:** observações e ressalvas específicas.

As demais etapas devem permanecer reutilizáveis enquanto não houver necessidade real de alteração.

## 5. Estado atual identificado no código

### 5.1 Motor 360

O Motor 360 mantém a administradora selecionada em `investorState.administrator` e os grupos selecionados em `investorState.selectedGroupIds`.

Os grupos carregam a propriedade `administradora`. A seleção atual impede a composição de grupos de administradoras diferentes, exibindo a mensagem de que devem ser selecionados grupos de apenas uma administradora.

Referência principal: `backend/static/js/app.js`.

### 5.2 Entrada do Estudo Financeiro

O avanço para o estudo ocorre por `activateScreen("estudo")`. Essa função valida pendências do Motor 360 e chama `renderFinancialStudyScreen()`.

`renderFinancialStudyScreen()` executa os renderizadores atuais das etapas, incluindo:

- `renderFinancialStudySelectedAdministrator()`;
- `renderFinancialStudyInvestment()`;
- `renderFinancialStudySummary()`;
- `renderFinancialStudyBenefits()`;
- `renderFinancialStudyContracting()`;
- `renderFinancialStudyContemplationHistory()`;
- `renderFinancialStudyProjection()`;
- `renderFinancialStudyAdhesionDates()`;
- `updateFinancialStudyActionState()`.

### 5.3 Especialização já existente

O código já possui um cadastro de benefícios do Itaú em `FINANCIAL_STUDY_ADMINISTRATOR_BENEFITS`.

Esse mecanismo é um precedente para a solução futura, mas ainda não representa um sistema completo de templates ou políticas. Hoje a especialização está concentrada em benefícios; ela deve evoluir para uma resolução centralizada de política.

### 5.4 Salvamento e imutabilidade

Na aprovação, o frontend cria:

- um snapshot dos dados do Motor 360;
- uma cópia do HTML renderizado das 12 etapas;
- dados do cliente;
- auditoria e versões do motor;
- dados de cenários, cotas e lances.

O payload é enviado para `POST /api/financial-studies`. O backend persiste o snapshot e o `document_html`, usados pelo Histórico, pelo estudo compartilhado e pelo PDF.

O estudo aprovado deve permanecer visual e financeiramente imutável, mesmo que uma política seja alterada posteriormente.

## 6. Política Comercial e de Cálculo

Cada política representa as regras aplicáveis a uma combinação de:

```text
Administradora + finalidade do bem + versão
```

Exemplos:

```text
itau-imovel-v1
cnp-imovel-v1
porto-automovel-v1
santander-construcao-v1
```

### 6.1 Dimensões da política

#### Identificação

- identificador técnico;
- nome da administradora;
- tipo de bem ou finalidade;
- versão;
- data de vigência;
- origem da regra;
- status: ativa, inativa ou em revisão.

#### Cálculo do lance

- base de cálculo: `credito` ou `saldo_devedor`;
- lance livre permitido;
- lance fixo permitido;
- percentual do lance fixo;
- múltiplas modalidades na mesma assembleia;
- limite mínimo ou máximo de lance;
- regra de arredondamento.

#### Lance embutido

- permitido ou não;
- percentual máximo;
- percentual por finalidade;
- se reduz o crédito líquido;
- se compõe o lance total;
- se afeta parcela, saldo ou ambos;
- regra para crédito com embutido;
- regra para crédito sem embutido.

#### Parcelas

- parcela reduzida permitida;
- percentuais disponíveis;
- período de redução;
- base sobre a qual a redução é aplicada;
- parcela inicial;
- parcela pós-contemplação;
- regra de reajuste.

#### Crédito

- crédito total;
- crédito contratado;
- crédito líquido disponível;
- cálculo por cota;
- cálculo para múltiplas cotas;
- composição do crédito em cenários.

#### Reajuste

- índice: INCC, INPC, IPCA ou outro;
- percentual fixo adicional, se houver;
- periodicidade;
- impacto na projeção;
- impacto na apresentação.

#### Liberação e utilização

- liberação integral ou faseada;
- condições de liberação;
- exigência de garantia;
- utilização para terreno;
- construção simultânea;
- compra de imóvel pronto;
- quitação de financiamento;
- outras restrições.

#### Apresentação

- benefícios;
- textos comerciais;
- observações de contratação;
- mensagens de alerta;
- notas de rodapé;
- rótulos específicos, quando necessários.

## 7. Regra central do crédito líquido

O sistema deve separar o valor bruto do crédito da regra de disponibilidade líquida.

Modelo conceitual:

```javascript
creditoBruto = creditoDaCarta * quantidadeDeCotas
lanceEmbutido = percentualEmbutido * creditoBruto

se politica.descontaEmbutidoDoCreditoLiquido:
    creditoLiquido = creditoBruto - lanceEmbutido
senão:
    creditoLiquido = creditoBruto
```

O nome técnico da regra deve ser explícito e não depender de textos espalhados na interface. Uma propriedade recomendada é:

```text
embeddedBidReducesNetCredit
```

Exemplo conceitual:

```javascript
const result = {
  creditTotal: 600000,
  embeddedBid: 180000,
  netCreditAvailable: 420000,
  policyId: "itau-imovel-v1"
};
```

Para outra política:

```javascript
const result = {
  creditTotal: 600000,
  embeddedBid: 180000,
  netCreditAvailable: 600000,
  policyId: "cnp-imovel-v1"
};
```

Os exemplos acima são estruturais. Os percentuais e regras reais devem ser confirmados antes de serem cadastrados como regras produtivas.

## 8. Resultado financeiro padronizado

As políticas podem calcular de formas diferentes, mas devem devolver um contrato de resultado comum para a interface.

Exemplo:

```json
{
  "credit_total": 600000,
  "credit_contracted": 600000,
  "credit_net_available": 420000,
  "embedded_bid": 180000,
  "embedded_bid_percent": 30,
  "own_bid": 60000,
  "total_bid": 240000,
  "initial_installment": 3500,
  "reduced_installment": 2450,
  "outstanding_balance": 540000,
  "bid_calculation_base": "credito",
  "policy_id": "itau-imovel-v1",
  "policy_version": "1.0"
}
```

O Quadro Resumo deve receber esse resultado padronizado. Ele não deve repetir regras específicas de cada administradora.

## 9. Resolução da política

A resolução deve considerar, nesta ordem:

1. administradora efetivamente selecionada no Motor 360;
2. tipo de bem informado no Perfil do Cliente;
3. finalidade ou modalidade, quando aplicável;
4. política ativa e vigente;
5. fallback explícito, caso ainda não exista política específica.

Modelo conceitual:

```javascript
resolveCommercialPolicy({
  administrator: investorState.administrator,
  assetType: clientProfile.tipo_bem,
  purpose: clientProfile.objetivo
});
```

O sistema não deve escolher a política pelo primeiro grupo encontrado sem validar a composição inteira.

## 10. Organização das funções

A implementação futura deve manter separadas as responsabilidades abaixo.

### Resolver de política

Responsável por descobrir qual regra deve ser aplicada.

```text
resolveCommercialPolicy()
```

### Motor de cálculo

Responsável por calcular valores financeiros com base na política.

```text
calculateScenarioMetrics()
calculateNetCredit()
calculateEmbeddedBid()
calculateInstallment()
calculateOutstandingBalance()
```

### Normalizador de resultado

Responsável por transformar resultados específicos em um formato comum.

```text
normalizeScenarioFinancialResult()
```

### Renderizador do Template

Responsável por exibir as 12 etapas e consumir resultados já calculados.

```text
renderFinancialStudyScreen()
renderFinancialStudySummary()
renderFinancialStudyBenefits()
renderFinancialStudyContracting()
```

### Persistência

Responsável por salvar a versão exata usada no estudo.

```text
financialStudyApprovalSnapshot()
POST /api/financial-studies
```

O renderizador não deve conter fórmulas específicas de administradoras quando essas fórmulas puderem ficar na política ou no motor de cálculo.

## 11. Modelo de dados recomendado

### 11.1 Registro da política

```json
{
  "id": "itau-imovel-v1",
  "administrator": "ITAÚ",
  "administrator_key": "itau",
  "asset_type": "imovel",
  "purpose": "aquisicao",
  "version": "1.0",
  "status": "active",
  "effective_from": "2026-11-30",
  "rules": {
    "bid_base": "credito",
    "fixed_bid_percent": 40,
    "free_bid_allowed": true,
    "fixed_bid_allowed": true,
    "one_mode_per_assembly": true,
    "embedded_bid_allowed": true,
    "embedded_bid_max_percent": 30,
    "embedded_bid_reduces_net_credit": true,
    "reduced_installment_percent": [30, 50],
    "adjustment_index": "INCC",
    "credit_release_mode": "integral"
  },
  "presentation": {
    "benefits": [],
    "contracting_notes": [],
    "restrictions": []
  }
}
```

Os valores da imagem fornecida pelo usuário são referência para o desenho do modelo. Antes de serem utilizados como regra de produção, devem ser conferidos e aprovados pela fonte comercial ou operacional responsável.

### 11.2 Metadados do Template no snapshot

Todo estudo aprovado deve guardar explicitamente:

```json
{
  "template": {
    "id": "financial-study-v1",
    "version": "1.0"
  },
  "commercial_policy": {
    "id": "cnp-imovel-v1",
    "administrator": "CNP",
    "asset_type": "imovel",
    "version": "1.0"
  }
}
```

A administradora também deve permanecer registrada nos grupos e nos dados de auditoria, mas não deve ser a única forma de identificar qual política foi aplicada.

## 12. Requisitos funcionais

### RF01 — Seleção de administradora

O operador deve selecionar uma administradora no Motor 360.

### RF02 — Composição de uma administradora

O sistema deve impedir a composição de grupos de administradoras diferentes.

### RF03 — Resolução automática

Ao avançar para o estudo, o sistema deve resolver automaticamente a política da administradora selecionada.

### RF04 — Resolução por tipo de bem

Quando a administradora tiver regras diferentes para imóvel, automóvel e construção, o sistema deve selecionar a política correta conforme o Perfil do Cliente.

### RF05 — Cenário sem embutido

O sistema deve calcular o crédito, parcela, lance e saldo segundo a política aplicável ao cenário sem lance embutido.

### RF06 — Cenário com embutido

O sistema deve calcular o crédito líquido segundo a regra específica da administradora para o lance embutido.

### RF07 — Base do lance

O sistema deve identificar se o lance é calculado sobre crédito ou saldo devedor.

### RF08 — Lance fixo e livre

O sistema deve respeitar as modalidades permitidas e os percentuais aplicáveis.

### RF09 — Quadro Resumo

O Quadro Resumo deve exibir valores padronizados calculados pela política, sem duplicar fórmulas específicas na camada visual.

### RF10 — Conteúdo comercial

As etapas informativas devem exibir benefícios, restrições e condições da administradora selecionada.

### RF11 — Snapshot

O estudo aprovado deve guardar o template, a política, as versões e os resultados efetivamente usados.

### RF12 — Imutabilidade

Alterações futuras em uma política não devem modificar estudos já aprovados.

### RF13 — Fallback

Se não houver política específica, o sistema deve informar o operador e usar um fallback explicitamente definido, nunca uma regra silenciosa.

### RF14 — Auditoria

O sistema deve permitir identificar por que um valor foi calculado, qual política foi usada e qual versão estava ativa.

## 13. Requisitos não funcionais

- As fórmulas devem ser testáveis sem depender do DOM.
- A política deve ser versionada.
- O cálculo deve ser determinístico.
- A prévia, o snapshot, o histórico, o compartilhamento e o PDF devem representar a mesma versão.
- A mudança de política não deve exigir duplicação das 12 etapas.
- O sistema deve manter compatibilidade com estudos já salvos.
- O código deve distinguir regra comercial, regra financeira e apresentação.
- O operador deve receber mensagens claras quando faltar uma política.
- Dados comerciais não confirmados não devem ser tratados como verdade produtiva.

## 14. Critérios de aceite

### CA01 — Template comum

Para duas administradoras diferentes, as 12 etapas devem existir na mesma ordem e com o mesmo layout-base, salvo variação formal aprovada.

### CA02 — Política Itaú

Ao selecionar Itaú e imóvel, o sistema deve resolver a política Itaú de imóvel e registrar sua identificação no snapshot.

### CA03 — Política CNP

Ao selecionar CNP e imóvel, o sistema deve resolver a política CNP de imóvel e registrar sua identificação no snapshot.

### CA04 — Diferença de crédito líquido

Dados equivalentes devem produzir resultados diferentes quando as políticas definirem tratamento diferente para o lance embutido.

### CA05 — Cenários independentes

O cenário sem embutido e o cenário com embutido devem ser calculados separadamente.

### CA06 — Base do lance

O resultado deve informar se a base utilizada foi crédito ou saldo devedor.

### CA07 — Quadro Resumo

O Quadro Resumo deve exibir o resultado calculado, a modalidade e os valores relevantes sem recalcular de forma divergente.

### CA08 — Tipo de bem

Quando houver política distinta para automóvel, imóvel ou construção, a troca do tipo de bem deve alterar a política resolvida.

### CA09 — Histórico

O estudo salvo deve continuar exibindo os valores originais mesmo após mudança da política ativa.

### CA10 — PDF e compartilhamento

O PDF e o estudo compartilhado devem utilizar o HTML e os metadados da mesma aprovação.

### CA11 — Fallback

Uma administradora sem política cadastrada deve gerar alerta operacional e não deve receber silenciosamente a regra de outra administradora.

### CA12 — Auditoria

Deve ser possível identificar template, política, versão, administradora, tipo de bem e execução do Motor 360 usados no estudo.

## 15. Plano de implementação por fases

### Fase 0 — Contrato e inventário

- confirmar os nomes oficiais das administradoras;
- confirmar tipos de bem suportados;
- confirmar a tabela comercial com a área responsável;
- inventariar todos os cálculos atuais;
- definir o contrato de resultado financeiro;
- definir identificadores e versões.

### Fase 1 — Resolver de política

- criar registro central de políticas;
- normalizar nomes de administradoras;
- resolver política por administradora e tipo de bem;
- implementar fallback explícito;
- adicionar testes unitários do resolvedor.

### Fase 2 — Isolar cálculos

- extrair fórmulas do Quadro Resumo e do Motor 360;
- criar funções puras de cálculo;
- implementar base crédito/saldo devedor;
- implementar regra do lance embutido;
- implementar lance fixo e livre;
- implementar parcelas reduzidas;
- normalizar o resultado.

### Fase 3 — Integrar o Motor 360

- passar a política para o cálculo dos cenários;
- garantir que Motor 360 e Estudo usem a mesma política;
- registrar política no resultado da análise;
- validar o bloqueio de múltiplas administradoras.

### Fase 4 — Integrar o Template

- manter as 12 etapas comuns;
- fazer as etapas consumirem o contexto resolvido;
- atualizar o Quadro Resumo;
- atualizar benefícios, contratação e observações;
- remover condicionais específicas espalhadas pelo frontend.

### Fase 5 — Snapshot e histórico

- incluir `template_id` e `template_version`;
- incluir `policy_id` e `policy_version`;
- incluir tipo de bem e finalidade;
- validar compatibilidade com estudos antigos;
- manter o HTML aprovado imutável.

### Fase 6 — PDF e compartilhamento

- validar que ambos preservam o resultado aprovado;
- exibir informações comerciais necessárias;
- confirmar que não há recálculo divergente na camada pública.

### Fase 7 — Validação operacional

- testar todos os cenários com operadores;
- comparar Motor 360, prévia, snapshot, histórico e PDF;
- aprovar a matriz de regras por administradora;
- documentar exceções.

## 16. Estratégia de testes

### Testes unitários

- resolver política por administradora;
- resolver política por tipo de bem;
- calcular lance sobre crédito;
- calcular lance sobre saldo devedor;
- aplicar ou não desconto do embutido;
- calcular parcela reduzida;
- calcular cenários com uma e várias cotas;
- testar arredondamentos;
- testar fallback.

### Testes de contrato

- estrutura da política;
- estrutura do resultado financeiro;
- campos do snapshot;
- compatibilidade de estudos legados;
- presença do `document_html`.

### Testes de integração

- Motor 360 → Estudo;
- Estudo → aprovação;
- aprovação → Histórico;
- Histórico → compartilhamento;
- Histórico → PDF.

### Matriz mínima de cenários

| Administradora | Tipo de bem | Cenário | Base do lance | Embutido | Múltiplas cotas |
|---|---|---|---|---|---|
| Itaú | Imóvel | Sem embutido | Crédito | Não | Sim |
| Itaú | Imóvel | Com embutido | Crédito | Sim | Sim |
| CNP | Imóvel | Sem embutido | Crédito | Não | Sim |
| CNP | Imóvel | Com embutido | Crédito | Sim | Sim |
| Porto | Automóvel | Sem embutido | Saldo devedor | Não | Sim |
| Santander | Construção | Com embutido | Conforme política | Sim | Sim |

Os percentuais reais devem ser preenchidos somente após validação da matriz comercial.

## 17. Riscos e controles

### Risco: cálculo duplicado

**Controle:** um único motor de cálculo deve produzir o resultado consumido pelo Motor 360 e pelo Quadro Resumo.

### Risco: regra espalhada no frontend

**Controle:** usar política centralizada e funções puras.

### Risco: política alterada sem versionamento

**Controle:** toda política ativa deve possuir versão e vigência.

### Risco: estudo antigo mudar

**Controle:** salvar snapshot, HTML e metadados da política aplicada.

### Risco: tipo de bem incorreto

**Controle:** validar o tipo de bem antes de resolver a política e exibir alerta quando ausente.

### Risco: dados da tabela comercial incompletos

**Controle:** separar referência recebida de regra aprovada e manter status “em revisão”.

### Risco: PDF divergir da tela

**Controle:** gerar o PDF a partir do snapshot aprovado, sem refazer o cálculo com a política atual.

## 18. Decisões ainda pendentes

As decisões abaixo precisam ser fechadas antes da implementação produtiva:

- lista definitiva das seis administradoras;
- nomes técnicos normalizados;
- tipos de bem disponíveis no Perfil do Cliente;
- política oficial de cada administradora;
- tratamento exato do lance embutido;
- definição de crédito bruto, contratado e líquido;
- regras de parcela reduzida;
- percentuais e limites de lance;
- arredondamentos;
- vigência das regras;
- responsável pela aprovação das informações comerciais;
- comportamento quando uma administradora não tiver política cadastrada;
- necessidade de políticas distintas para construção e automóvel;
- campos comerciais que serão exibidos ao cliente;
- formato final dos templates compartilhado e PDF.

## 19. Checklist obrigatório antes de alterar o código

- [ ] A política da administradora está documentada.
- [ ] O tipo de bem está definido.
- [ ] A base do lance está confirmada.
- [ ] O tratamento do lance embutido está confirmado.
- [ ] A regra do crédito líquido está confirmada.
- [ ] As regras de lance fixo e livre estão confirmadas.
- [ ] A regra de parcela reduzida está confirmada.
- [ ] A regra de reajuste está confirmada.
- [ ] A regra de liberação está confirmada.
- [ ] As restrições comerciais estão confirmadas.
- [ ] O identificador e a versão da política foram definidos.
- [ ] O resultado financeiro padronizado foi definido.
- [ ] Os testes de equivalência foram planejados.
- [ ] O impacto no snapshot, histórico, compartilhamento e PDF foi revisado.

## 20. Estado inicial do trabalho

### Já realizado

- definição oficial do Template como conjunto de 12 etapas;
- documentação inicial em `docs/TEMPLATE_ESTUDO_FINANCEIRO.md`;
- comentário da definição no HTML principal;
- inspeção do fluxo Motor 360 → Estudo Financeiro;
- decisão pela arquitetura híbrida;
- decisão de manter um layout visual comum;
- identificação da necessidade de políticas por administradora e tipo de bem;
- identificação da necessidade de versionar política e snapshot.

### Ainda não realizado

- nenhuma política produtiva foi cadastrada;
- nenhuma fórmula foi alterada;
- nenhum cálculo foi extraído ou refatorado;
- nenhum campo `template_id` ou `policy_id` foi adicionado ao snapshot;
- nenhuma alteração funcional foi implementada com base neste documento;
- a tabela comercial ainda precisa ser confirmada como fonte oficial.

## 21. Regra de continuidade do projeto

Em cada nova sessão de desenvolvimento, consultar nesta ordem:

1. este documento;
2. `docs/TEMPLATE_ESTUDO_FINANCEIRO.md`;
3. `docs/MAPEAMENTO_ESTUDO_FINANCEIRO_MOTOR360.md`;
4. o estado atual do Git;
5. os testes relacionados ao Motor 360 e ao Estudo Financeiro.

Antes de implementar uma nova administradora, atualizar a seção de decisões pendentes, criar a política versionada e definir os critérios de aceite específicos.

Antes de alterar qualquer fórmula, comparar o resultado atual do Motor 360, da prévia, do snapshot, do histórico e do PDF.

## 22. Resultado esperado

Ao final da implementação, o operador deverá conseguir:

1. selecionar uma administradora no Motor 360;
2. selecionar grupos e cenários dessa administradora;
3. avançar para o Estudo Financeiro;
4. receber automaticamente a política correta;
5. visualizar as mesmas 12 etapas do Template;
6. ver o Quadro Resumo calculado segundo a regra daquela administradora;
7. receber textos e restrições comerciais correspondentes;
8. aprovar o estudo;
9. recuperar no histórico exatamente os valores e a política utilizados;
10. compartilhar e gerar PDF sem divergência.

Este resultado deve ser alcançado sem criar seis cópias independentes da estrutura completa do Estudo Financeiro.
