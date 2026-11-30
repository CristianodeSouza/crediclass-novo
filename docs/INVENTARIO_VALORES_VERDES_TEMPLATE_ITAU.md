# Inventário inicial dos valores variáveis do Template Itaú Imóveis

Este inventário identifica os principais valores variáveis exibidos em verde nas 12 etapas. Os campos foram agrupados por escopo para evitar confundir valores por cota, cenário e consolidados.

| Etapa | Campo auditável | Escopo | Origem principal | Tipo |
|---|---|---|---|---|
| 1 | identificação do cliente e contexto | estudo | perfil do cliente | extraído |
| 2 | crédito disponível, taxa anual, prazo e custo estimado | estudo | Motor 360 e simulação | calculado |
| 3 | administradora, grupos, cartas e critérios de seleção | grupo | Motor 360 | extraído/calculado |
| 4 | carta contratada | consolidado/cota | `scenario.credito_contratado` | extraído/somado |
| 4 | crédito líquido | consolidado/cota | `scenario.credito_liquido_projetado` | extraído |
| 4 | lance embutido | cenário/cota | `scenario.lance_embutido` | extraído |
| 4 | lance manual | cenário/cota | `manualBidValuesFor()` | informado |
| 4 | lance total | cenário/cota | lance manual + embutido | calculado |
| 4 | parcela inicial | cenário/cota | `scenario.parcela_inicial` | extraído |
| 4 | parcela pós-contemplação | cota | saldo, parcela, lances e prazo | calculado |
| 4 | saldo devedor | cenário/cota | `scenario.saldo_devedor` | extraído |
| 4 | prazo | grupo/cota/consolidado | `financialStudyRemainingTerm()` | extraído/média |
| 4 | taxa ADM total | grupo/consolidado | `item.taxa_adm` | extraído/ponderado |
| 4 | taxa ADM anual | grupo/consolidado | taxa anual ou taxa total × 12 ÷ prazo | calculado/estimado |
| 4 | taxa administrativa em valor | consolidado | crédito contratado × taxa | calculado |
| 4 | fundo de reserva total | grupo/consolidado | `item.fundo_reserva` | extraído/ponderado |
| 4 | fundo de reserva anual | grupo/consolidado | fundo total × 12 ÷ prazo | calculado/estimado |
| 5 | especialistas e serviços | etapa | conteúdo institucional | extraído |
| 6 | benefícios da administradora | administradora | regras institucionais | extraído |
| 7 | contratos, parcelas, taxas, fundos e prazos | contrato/cota | métricas do Motor 360 | extraído/calculado |
| 8 | estratégia, lance ideal e perfil | cenário/perfil | histórico e perfis do Motor 360 | calculado |
| 9 | histórico de lances e contemplações | grupo | dados históricos do Motor 360 | extraído/calculado |
| 10 | projeção e médias de contemplação | grupo/perfil | histórico e estratégia | calculado |
| 11 | datas limite e assembleias | grupo | mapa de assembleias | extraído/calculado |
| 12 | considerações, ressalvas e responsabilidade | etapa | texto institucional e regras | extraído |

Os campos da etapa 4 e dos contratos são a primeira entrega persistida em `audit_values`. A expansão para todas as demais chaves deve seguir este inventário, sem alterar as fórmulas existentes.

## Chaves técnicas já implementadas

- `quadro_resumo.carta_credito`
- `quadro_resumo.credito_liquido`
- `quadro_resumo.lance_embutido`
- `quadro_resumo.lance_manual`
- `quadro_resumo.lance_total`
- `quadro_resumo.parcela_inicial`
- `quadro_resumo.prazo`
- `quadro_resumo.taxa_adm_ano`
- `quadro_resumo.taxa_adm_total`
- `quadro_resumo.fundo_reserva_ano`
- `quadro_resumo.fundo_reserva_total`
- `quadro_resumo.taxa_adm_valor`
- `quadro_resumo.cota.parcela_pos`
- `quadro_resumo.cota.saldo_devedor`
- `quadro_resumo.sorteio.prazo`
