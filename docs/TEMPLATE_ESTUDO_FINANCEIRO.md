# Template do Estudo Financeiro

## Definição oficial

No CrediClass, **Template do Estudo** é o conjunto completo das etapas que compõem um estudo financeiro.

Essa definição deve ser usada como referência para novas funcionalidades, alterações de layout, geração de PDF, estudos compartilhados, histórico e validações automatizadas.

## Composição atual

O template vigente é composto por 12 etapas, nesta ordem:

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

## Fonte no código

As etapas estão declaradas no documento principal do estudo em:

- `backend/static/index.html`

Cada etapa é identificada pelo atributo `data-study-part`, numerado de `1` a `12`, e pelo atributo `data-study-part-name`.

O conjunto desses elementos representa o **Template do Estudo**. Uma etapa isolada não deve ser tratada como um template completo.

## Regra de manutenção

Ao adicionar, remover, renomear ou reordenar uma etapa, atualizar este documento e revisar todos os consumidores do template, incluindo a prévia do operador, o estudo salvo/compartilhado, o PDF e os testes relacionados.

> Observação: a etapa 6 possui título dinâmico na tela, embora seu nome histórico no código faça referência ao Itaú. A nomenclatura oficial do template é **PRINCIPAIS BENEFÍCIOS**.
