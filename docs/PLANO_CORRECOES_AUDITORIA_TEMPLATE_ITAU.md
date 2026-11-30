# Plano de Correções da Auditoria do Template Itaú Imóveis

## Objetivo

Corrigir e fortalecer a aba **Configurações / Templates do Estudo**, transformando-a em uma auditoria confiável do Template Modelo Itaú Imóveis, sem alterar indevidamente os cálculos já aprovados do Motor 360.

O plano responde à auditoria realizada sobre o commit `121b152` e deve ser executado antes da criação dos templates das demais administradoras.

## Resultado esperado

Em produção, o operador deverá conseguir verificar, com dados reais e rastreáveis:

- quais são as 12 etapas do template;
- quais variáveis cada etapa utiliza;
- a origem de cada variável;
- os fallbacks aplicados;
- a unidade do valor;
- a fórmula ou composição utilizada;
- um exemplo numérico real do último estudo Itaú Imóveis;
- a função responsável pelo cálculo;
- a versão do template e da política;
- a origem e a versão do código publicado.

A aba deverá ser somente leitura. Nenhuma regra poderá ser editada pelo operador.

## Prioridade das correções

| Prioridade | Tema | Motivo |
|---|---|---|
| P0 | Confiabilidade dos cálculos documentados | A tela pode afirmar uma fórmula diferente da usada pelo sistema. |
| P0 | Identificação correta do estudo Itaú Imóveis | O exemplo atual não comprova o tipo de bem. |
| P0 | Busca do último estudo | O limite de 20 registros pode omitir o estudo correto. |
| P1 | Snapshot e versionamento | Estudos aprovados precisam preservar a política efetivamente aplicada. |
| P1 | Volume de leituras | A abertura pode exceder a cota do Google Sheets. |
| P1 | Permissão de auditoria | O operador precisa conseguir consultar a área se essa for a regra de negócio. |
| P1 | Fórmula da parcela pós-contemplação | Deve haver consistência por cota e com o snapshot. |
| P2 | Usabilidade e estados de erro | O operador deve distinguir ausência de dados, erro e carregamento. |
| P2 | Responsividade | A auditoria precisa ser legível em telas menores. |

## Entrega 1 — Fonte única para fórmulas e metadados

### Problema

Os nomes, origens e fórmulas exibidos na aba são mantidos manualmente em `STUDY_TEMPLATE_AUDIT`. Isso já gerou funções inexistentes e uma descrição incorreta da taxa ADM anual.

### Implementação prevista

Criar um registro técnico versionado para cada variável auditável, contendo:

- chave da variável;
- nome exibido;
- função real;
- caminho de origem;
- fallback;
- unidade;
- fórmula legível;
- função de cálculo;
- local de exibição;
- exemplo esperado;
- etapa associada.

A tela deve consumir esse registro, evitando documentação paralela desconectada do cálculo.

### Critérios de aceite

- Nenhuma função exibida na auditoria pode deixar de existir no código.
- A taxa ADM anual deve documentar a regra real: `item.taxa_adm_ano ?? item.taxa_ano`; na ausência, o fallback efetivamente usado pelo código.
- A tela deve informar claramente quando um valor é origem da planilha, Motor 360, snapshot ou estimativa.
- Cada variável deve apresentar nome, unidade, origem, fallback, fórmula e local de exibição.
- Deve existir teste automatizado para funções e chaves documentadas.

## Entrega 2 — Auditoria completa do Quadro Resumo

### Problema

O Quadro Resumo apresenta apenas descrições resumidas, sem explicar completamente a composição dos valores.

### Implementação prevista

Documentar, no mínimo:

- `selectedItems`;
- `items`;
- `scenarioId`;
- `scenario`;
- `quotas`;
- `credito_contratado`;
- `credito_liquido_projetado`;
- `lance_embutido`;
- lance manual por cota;
- lance total;
- parcela inicial;
- parcela pós-contemplação;
- saldo devedor;
- prazo restante;
- taxa ADM anual;
- taxa ADM total;
- valor da taxa ADM;
- fundo de reserva anual;
- fundo de reserva total;
- médias ponderadas;
- totais consolidados;
- contratos por cenário.

### Critérios de aceite

- Para cada variável, o operador consegue identificar a entrada e a saída.
- A tela mostra fórmula textual e exemplo numérico.
- O cenário sem embutido e o cenário com embutido são documentados separadamente.
- A composição por cota e a consolidação total são apresentadas em blocos distintos.
- A taxa percentual não pode ter o mesmo rótulo do valor monetário.
- O prazo restante e o prazo pós-contemplação devem ter nomes diferentes.

## Entrega 3 — Exemplo real do último estudo Itaú Imóveis

### Problema

O frontend consulta somente os últimos 20 estudos gerais e identifica Itaú, mas não comprova o tipo de bem. Também usa somente o primeiro contrato para algumas taxas.

### Implementação prevista

Criar uma consulta backend específica, conceitualmente:

```text
GET /api/financial-studies/latest
  ?administrator=itau
  &asset_type=imovel
  &status=Aprovado
```

O backend deve:

- filtrar a administradora;
- filtrar o tipo de bem;
- filtrar o status aprovado;
- localizar o último estudo de todo o histórico;
- devolver somente o estudo necessário;
- utilizar cache controlado;
- não descompactar e consultar todos os estudos a cada abertura.

### Critérios de aceite

- O último Itaú Imóveis é encontrado mesmo quando existirem mais de 20 estudos posteriores de outras administradoras.
- Um estudo Itaú Automóvel não aparece como exemplo de Itaú Imóveis.
- Um estudo em revisão não aparece como aprovado.
- A tela mostra o ID, cliente, data, grupos, cenários e contratos.
- O exemplo não recalcula os valores.
- O exemplo utiliza o snapshot persistido da aprovação.
- Se não houver estudo elegível, a mensagem é clara e diferente de erro de API.

## Entrega 4 — Snapshot completo e versionado

### Problema

O snapshot atual não preserva de forma suficiente o tipo de bem, o template, a política e alguns valores resolvidos exibidos ao cliente.

### Implementação prevista

Adicionar ao snapshot:

```json
{
  "template_id": "financial-study-itau-imovel-v1",
  "template_version": "1.0",
  "policy_id": "itau-imovel-v1",
  "policy_version": "1.0",
  "asset_type": "imovel",
  "asset_type_source": "perfil_do_cliente",
  "resolved_values": {
    "taxa_adm_ano": null,
    "fundo_reserva_ano": null,
    "prazo": null
  }
}
```

Os valores resolvidos devem guardar origem e regra, inclusive quando forem estimados.

### Critérios de aceite

- Todo estudo novo guarda template, política, versão e tipo de bem.
- Estudos antigos continuam abrindo sem erro.
- O histórico identifica a versão usada na aprovação.
- Alterar a política atual não altera estudos antigos.
- O exemplo real usa os valores salvos no snapshot.

## Entrega 5 — Fórmula da parcela pós-contemplação

### Problema

Existem caminhos diferentes para prazo e parcela pós-contemplação. O detalhamento por cota pode dividir um total e não representar o lance individual daquela cota.

### Implementação prevista

Unificar a regra e documentar:

```text
parcela_pós =
(saldo_devedor - parcela_inicial - lance_total_da_cota)
÷ (prazo_restante - 1)
```

O cálculo deve usar o lance manual específico de cada cota:

```text
lance_total_da_cota = lance_manual_da_cota + lance_embutido_da_cota
```

### Critérios de aceite

- Com duas cotas e lances manuais diferentes, cada cota apresenta seu próprio resultado.
- O resultado da tela é igual ao `post_contemplation_installment` do snapshot.
- A fórmula aparece na auditoria.
- O prazo usado é o mesmo no Motor 360, snapshot, tela e PDF.
- O caso real auditado reproduz os valores de R$ 1.799,08 e R$ 1.646,27.

## Entrega 6 — Taxas e fundo de reserva

### Problema

O bloco do exemplo usa os valores do primeiro contrato e pode mostrar fundo de reserva anual como “Não informado”, mesmo quando o estudo exibiu uma estimativa.

### Implementação prevista

Aplicar a mesma regra do Quadro Resumo:

- taxa ADM anual por contrato;
- fundo de reserva anual por contrato;
- origem de cada percentual;
- média ponderada pelo crédito contratado;
- valor monetário por contrato quando aplicável.

### Critérios de aceite

- O exemplo real usa média ponderada, não o primeiro contrato.
- O fundo anual exibido coincide com o estudo aprovado.
- Valores estimados aparecem como estimados.
- Valores ausentes aparecem como ausentes, sem serem confundidos com erro.
- O percentual e o valor monetário têm rótulos distintos.

## Entrega 7 — Busca, cache e desempenho

### Problema

Abrir Configurações pode provocar dezenas de leituras no Google Sheets e exceder a cota.

### Implementação prevista

- Não carregar estudos ao abrir a tela inteira.
- Carregar o exemplo somente ao abrir a aba Templates do Estudo.
- Criar endpoint filtrado no backend.
- Adicionar cache de curta duração.
- Evitar chamadas paralelas para 20 detalhes.
- Usar timeout.

### Critérios de aceite

- Abrir Configurações na aba Usuários não chama `/financial-studies`.
- Abrir outra aba de Configurações não repete a consulta desnecessariamente.
- A consulta do último estudo faz uma chamada filtrada ou um número controlado de chamadas.
- A API lenta não deixa a tela carregando indefinidamente.
- A cota do Google Sheets não é excedida no uso normal.

## Entrega 8 — Estados de carregamento e erros

### Implementação prevista

Exibir estados distintos:

- Carregando;
- Dados encontrados;
- Nenhum estudo elegível;
- Erro de comunicação;
- Erro de validação do snapshot;
- Política ou tipo de bem ausente.

Adicionar botão somente de leitura operacional “Tentar novamente”, sem editar o template.

### Critérios de aceite

- Um erro não é apresentado como “nenhum estudo encontrado”.
- Existe no máximo um aviso ao usuário por falha de carregamento.
- O operador consegue tentar novamente sem recarregar a página.
- Após um novo estudo ser aprovado, a auditoria pode ser atualizada na mesma sessão.

## Entrega 9 — Permissão de auditoria

### Problema

`/api/configuracoes` exige perfil administrador, mas a necessidade apresentada é que o expert operador consiga auditar o template.

### Decisão necessária

Definir se a aba será acessível a:

- somente Administrador;
- Administrador e Operador;
- uma permissão específica de auditoria.

### Critérios de aceite

- O perfil autorizado acessa a auditoria sem erro 403.
- O perfil não autorizado não consegue editar nem consultar dados protegidos.
- A auditoria continua somente leitura para qualquer perfil.
- Falha no carregamento de usuários não impede a visualização do template.

## Entrega 10 — Validação visual e responsividade

### Implementação prevista

- Ajustar tabelas para telas pequenas.
- Permitir rolagem horizontal controlada.
- Evitar `nowrap` excessivo.
- Manter fórmula e origem legíveis.
- Diferenciar campos ausentes, estimados e calculados.

### Critérios de aceite

- A tela é legível em 375 px de largura.
- Nenhum texto essencial é cortado.
- As tabelas podem ser consultadas por rolagem horizontal quando necessário.
- As etapas continuam identificáveis em desktop e mobile.

## Entrega 11 — Testes automatizados

### Testes obrigatórios

- Toda função citada na auditoria existe.
- Toda etapa de 1 a 12 possui metadados.
- A fórmula da taxa ADM anual é compatível com a implementação.
- A fórmula da parcela pós-contemplação reproduz casos reais.
- A busca encontra Itaú além dos últimos 20 estudos.
- Automóvel não é classificado como imóvel.
- O snapshot contém template, política e tipo de bem.
- A média ponderada não usa o primeiro contrato indevidamente.
- Cotas com lances diferentes mantêm resultados individuais.
- Estados de vazio e erro são distintos.
- Não há consulta ao histórico ao abrir uma aba diferente de Templates.

## Sequenciamento recomendado

1. Fonte única de metadados e fórmulas.
2. Snapshot com tipo de bem, template e política.
3. Endpoint do último estudo com filtro e cache.
4. Correção da parcela pós-contemplação e dos fallbacks.
5. Correção de taxas e fundo de reserva.
6. Estados de erro e carregamento.
7. Permissões.
8. Responsividade.
9. Testes de integração e produção.

## Critérios de aceite em produção

O trabalho será considerado concluído somente quando todos os itens abaixo forem confirmados no ambiente publicado:

- [ ] O serviço Render responde sem 502.
- [ ] A aba Templates do Estudo abre sem erros no console.
- [ ] As 12 etapas aparecem.
- [ ] O Quadro Resumo mostra variáveis, origens, fórmulas, unidades e exemplos.
- [ ] A taxa ADM anual exibida coincide com o cálculo real.
- [ ] A parcela pós-contemplação coincide por cota com o snapshot.
- [ ] O último estudo Itaú Imóveis é localizado mesmo fora dos últimos 20 registros.
- [ ] Estudos de automóvel não são exibidos como imóveis.
- [ ] O fundo de reserva anual coincide com o estudo aprovado e informa se é estimado.
- [ ] Taxas e médias são consolidadas corretamente.
- [ ] O estudo real mostra dados do snapshot, sem recálculo.
- [ ] A tela distingue vazio, erro e carregamento.
- [ ] A aba não gera leituras ao abrir outras áreas de Configurações.
- [ ] O perfil autorizado consegue auditar.
- [ ] Nenhum controle permite editar o template.
- [ ] O layout funciona em desktop e mobile.
- [ ] Os testes automatizados passam.
- [ ] O commit publicado e a versão exibida na tela são identificáveis.

## Fora de escopo deste plano

- Criar templates das demais administradoras.
- Alterar a fórmula comercial do Itaú sem validação específica.
- Permitir edição de template pelo frontend.
- Criar checkbox de ativação para o operador.
- Reescrever as 12 etapas visuais.
- Alterar o comportamento do Motor 360 sem teste de equivalência.

## Regra de governança

Toda alteração futura deve:

1. atualizar a definição no código;
2. atualizar os metadados de auditoria derivados da fonte única;
3. atualizar os testes;
4. incrementar a versão quando houver mudança de regra;
5. validar um estudo real;
6. registrar commit;
7. verificar o ambiente publicado.

## Método obrigatório de desenvolvimento e publicação

Cada correção deve seguir quatro barreiras:

1. **Contrato:** atualizar a origem do dado, o snapshot e a descrição auditável; rejeitar aprovação quando administradora ou tipo de bem não puderem ser identificados sem ambiguidade.
2. **Validação local:** executar `node --check backend/static/js/app.js`, `git diff --check` e a suíte Python. Os testes devem cobrir filtro do último estudo, separação imóvel/automóvel, administradora exclusiva, fallback de fundo de reserva, prazo e cálculo individual por cota.
3. **Smoke test publicado:** após o push, verificar healthcheck, login, `/api/configuracoes` com operador, `/api/financial-studies/latest?administrator=itau&asset_type=imovel&status=Aprovado`, aba Templates, estados de carregamento/vazio/erro e console do navegador.
4. **Pós-produção:** somente considerar aprovado após conferir o commit exibido, um estudo real e a ausência de 502/5xx. Em falha, interromper expansão de templates e registrar causa, evidência e correção.

Nenhum deploy deve ser anunciado como concluído se a suíte local ou o smoke test pós-publicação não tiverem sido executados com sucesso.
