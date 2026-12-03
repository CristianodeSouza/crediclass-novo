# Matriz executável do contrato de auditoria

Esta matriz é a fonte de verdade do portão por fatia. O arquivo de teste contém 21 funções e o pytest coleta 31 casos, porque alguns testes são parametrizados. Cada caso pertence a exatamente um portão. Os testes backend são bloqueantes desde o início; a fatia `a` é apenas o coletor comportamental.

## Portões

| Portão | Executa | Bloqueia quando |
|---|---|---|
| `backend` | `/latest`, filtro de template/bem, vazio e erro | qualquer teste backend falha |
| `slice_a` | `tests/audit_cell_behavior.test.mjs` e contratos estáticos do helper | helper aceita entrada incompleta ou gera auditoria divergente |
| `slice_b` | registro, quadro resumo consolidado e valores reais | qualquer chave consolidada ou valor auditável falta |
| `slice_c` | IDs e fórmulas por cota | grupo/cenário/índice ou parcela individual diverge |
| `slice_d` | perfis de contemplação | perfil ou seus operandos não é auditável |
| `slice_e` | aba somente leitura, snapshot, estados e retry | aba recalcula, oculta ausência ou permite edição |
| `slice_f` | aprovação e identidade do commit | página aprova com commit divergente |

## 21 funções / 31 casos coletados

| Função/caso | Casos | Portão | Motivo |
|---|---:|---|---|
| `test_registry_declares_every_required_key` | 1 | b | manifesto completo |
| `test_registry_entries_are_complete` | 1 | b | unidade, escopo e função |
| `test_every_registry_key_is_rendered_and_every_rendered_key_is_registered` | 2 | b | estudo real e fixture de duas cotas |
| `test_every_value_cell_of_the_summary_is_keyed` | 1 | b | cada célula do quadro |
| `test_audit_ids_are_unique_and_quota_ids_identify_group_scenario_and_index` | 2 | c | IDs estruturais por seleção |
| `test_snapshot_ids_match_saved_html_and_display_equals_text` | 2 | b | HTML salvo e snapshot do resumo |
| `test_snapshot_reflects_only_the_last_rendered_selection` | 1 | b | coletor por renderização |
| `test_values_are_numbers_consistent_with_display` | 2 | b | valor numérico e display estrito |
| `test_calculated_and_estimated_entries_carry_identified_operands` | 2 | b | inputs e fórmula |
| `test_status_classification` | 1 | b | quatro status oficiais |
| `test_real_study_values_match_production_study` | 1 | b | fixture EF-1043 |
| `test_post_contemplation_installment_is_reproducible_from_its_operands` | 2 | c | parcela por cota |
| `test_consolidated_sums_equal_the_sum_of_their_quota_operands` | 5 | b | cinco consolidações |
| `test_two_quotas_in_the_same_scenario_are_audited_individually` | 1 | c | mesma chave, cotas distintas |
| `test_templates_tab_shows_only_snapshot_values_without_recalculating` | 1 | e | sem `sum/weighted/reduce` |
| `test_templates_tab_distinguishes_error_empty_and_offers_retry` | 1 | e | estados e retry |
| `test_templates_tab_is_read_only` | 1 | e | nenhum controle editável |
| `test_approval_is_blocked_when_page_commit_differs_from_server` | 1 | f | trava contra página antiga |
| `test_latest_skips_studies_without_audit_values` | 1 | backend | manifesto completo e seleção anterior válida |
| `test_latest_never_returns_automobile_for_property_template` | 1 | backend | imóvel não recebe automóvel |
| `test_latest_distinguishes_error_from_empty` | 1 | backend | vazio, incompleto e erro distintos |

**Total:** 21 funções e 31 casos. Os quatro testes que dependem de uma tela renderizada não são fatia `a`; começam em `b` ou `c`, quando o helper estiver conectado.

## `/latest`

Com `require_audit=true`, `audit_selection.required` é sempre `true`.

- Sem estudos: `study: null`, `ignored_count: 0`, `most_recent_ignored_id: null`.
- Só estudos incompletos: `study: null`, `ignored_count >= 1` e o ID mais recente ignorado é informado.
- Erro de leitura: HTTP diferente de 2xx e `success: false`; nunca é tratado como vazio.

Nenhum teste foi removido ou marcado como obsoleto. A matriz é versionada junto com os testes e qualquer alteração precisa explicar a mudança de contrato.
