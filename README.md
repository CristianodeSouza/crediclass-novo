# Crediclass Dashboard V3

Aplicacao interna para Larissa manter a base de grupos e Joyce gerar estudos financeiros.

## Stack

- Python 3.12
- FastAPI
- Uvicorn
- Pydantic
- Google Sheets API
- HTML5
- Bootstrap 5
- JavaScript Vanilla
- Chart.js
- Render

## Executar localmente

```bash
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Acesse `http://127.0.0.1:8000`.

## Etapa atual

Etapa 0 - Base:

- FastAPI servindo frontend estatico.
- Sidebar global.
- Navegacao entre telas sem reload.
- Cliente API em `api.js`.
- Health check em `/api/health`.

## Template do Estudo Financeiro

O **Template do Estudo** é a soma das 12 etapas que compõem um estudo financeiro. A definição oficial, a ordem das etapas e as regras de manutenção estão documentadas em [`docs/TEMPLATE_ESTUDO_FINANCEIRO.md`](docs/TEMPLATE_ESTUDO_FINANCEIRO.md).

A especificação balizadora para templates por administradora, políticas comerciais, fórmulas, snapshot, testes e fases de implementação está em [`docs/ESPECIFICACAO_TEMPLATE_ESTUDO_ADMINISTRADORAS.md`](docs/ESPECIFICACAO_TEMPLATE_ESTUDO_ADMINISTRADORAS.md). Este documento deve ser consultado antes de qualquer alteração funcional nesse fluxo.

O plano vigente de correções da auditoria do Template Itaú Imóveis, com entregas priorizadas e critérios de aceite em produção, está em [`docs/PLANO_CORRECOES_AUDITORIA_TEMPLATE_ITAU.md`](docs/PLANO_CORRECOES_AUDITORIA_TEMPLATE_ITAU.md).
