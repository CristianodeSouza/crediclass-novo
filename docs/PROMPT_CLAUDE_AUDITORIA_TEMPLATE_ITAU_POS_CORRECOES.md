# Prompt para auditoria pós correções do Template Itaú Imóveis

Audite somente por leitura a implementação publicada do CrediClass, sem alterar arquivos, sem commit e sem deploy.

Compare o código e a produção com estes documentos:

- `docs/ESPECIFICACAO_TEMPLATE_ESTUDO_ADMINISTRADORAS.md`
- `docs/PLANO_CORRECOES_AUDITORIA_TEMPLATE_ITAU.md`
- `docs/TEMPLATE_ESTUDO_FINANCEIRO.md`

A auditoria deve verificar:

1. Se a aba Templates do Estudo continua somente leitura.
2. Se as 12 etapas aparecem e são lidas do HTML real do Estudo Financeiro.
3. Se o Quadro Resumo documenta cada variável com nome, origem, fallback, unidade, fórmula, função e local de exibição.
4. Se a taxa ADM anual documentada corresponde exatamente à implementação.
5. Se a fórmula da parcela pós-contemplação é exibida e usa o lance manual da própria cota.
6. Se crédito contratado e crédito líquido estão claramente separados.
7. Se cenário sem embutido e cenário com embutido são documentados separadamente.
8. Se o snapshot salvo contém `template_id`, `template_version`, `policy_id`, `policy_version` e `asset_type`.
9. Se o exemplo real busca o último estudo aprovado exclusivamente de Itaú Imóveis.
10. Se um estudo Itaú Automóvel é excluído do exemplo de imóveis.
11. Se a busca não fica limitada aos últimos 20 estudos.
12. Se taxas e fundo de reserva são consolidados corretamente e não usam apenas o primeiro contrato.
13. Se prazo, taxa, fundo e crédito utilizam fallbacks consistentes.
14. Se o frontend diferencia carregamento, ausência de estudo e erro de API.
15. Se abrir Configurações em outra aba não dispara a busca do histórico antes de abrir Templates do Estudo.
16. Se a consulta não produz leituras excessivas no Google Sheets.
17. Se operadores autorizados conseguem acessar a auditoria sem possibilidade de edição.
18. Se o layout permanece legível em 375 px.
19. Se o Render responde sem 502 e o console não apresenta erros relacionados ao template.
20. Se os testes automatizados cobrem as fórmulas e os filtros principais.

Para cada problema, informe:

- severidade: crítico, alto, médio ou baixo;
- arquivo e linha/função;
- comportamento observado;
- comportamento esperado;
- impacto para a auditoria do operador;
- recomendação.

Também faça uma validação real usando o último estudo Itaú Imóveis aprovado e confira numericamente:

- crédito contratado;
- crédito líquido;
- lance embutido;
- lance manual;
- lance total;
- parcela inicial;
- parcela pós-contemplação por cota;
- taxa ADM anual;
- fundo de reserva anual;
- prazo.

Entregue um relatório final com:

- resumo executivo;
- itens corrigidos;
- itens ainda pendentes;
- divergências encontradas;
- critérios de aceite aprovados;
- critérios de aceite reprovados;
- evidências de produção;
- recomendação final para iniciar os templates das demais administradoras.
