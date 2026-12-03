# Mapa de campos auditáveis — Itaú Imóveis

## Convenção de prazo

- `quadro_resumo.prazo_medio`: média ponderada por quantidade de cotas.
- `quadro_resumo.prazo_sorteio_geral`: média ponderada de prazo restante menos um mês.
- `quadro_resumo.cota.prazo:<grupo>:<cenario>:<indice>`: prazo individual do contrato.
- Projeções mantêm a própria chave e não reutilizam o prazo do Quadro Resumo.

## Escopos

O manifesto `templates/manifests/financial-study-itau-imovel-v1.json` é a fonte de campos, unidades, escopos, status e exigência de operandos. A etapa 4 contém os valores financeiros, por cota, por cenário e por perfil. As demais etapas serão adicionadas como fase 2 sem alterar as fórmulas existentes.

## Regra de evidência

Cada valor exibido deve ter `data-audit-key` (chave base) e `data-audit-id` (instância única). O snapshot usa o `data-audit-id` como índice e preserva o valor bruto, o display, os operandos e a fórmula aplicada.
