# E2E por fatia

O E2E completo permanece informativo enquanto as fatias posteriores ainda não foram implementadas. O portão bloqueante deve executar somente as fatias entregues; o job informativo executa as demais e publica a contagem de falhas.

| Teste | Fatia | Motivo |
|---|---|---|
| `test_registry_declares_every_required_key` | b | Registro consolidado e manifesto |
| `test_registry_entries_are_complete` | b | Metadados das chaves |
| `test_every_registry_key_is_rendered_and_every_rendered_key_is_registered` | b | Renderização do Quadro Resumo |
| `test_every_value_cell_of_the_summary_is_keyed` | b | Células consolidadas |
| `test_audit_ids_are_unique_and_quota_ids_identify_group_scenario_and_index` | a/c | ID estrutural e cotas |
| `test_snapshot_ids_match_saved_html_and_display_equals_text` | a | Coletor e igualdade estrita |
| `test_snapshot_reflects_only_the_last_rendered_selection` | a | Coletor por renderização |
| `test_values_are_numbers_consistent_with_display` | a | Valor numérico e display |
| `test_calculated_and_estimated_entries_carry_identified_operands` | a | Inputs auditáveis |
| `test_status_classification` | b | Status do consolidado |
| `test_real_study_values_match_production_study` | b | Valores reais do resumo |
| `test_post_contemplation_installment_is_reproducible_from_its_operands` | c | Fórmula por cota |
| `test_consolidated_sums_equal_the_sum_of_their_quota_operands` | b | Consolidação |
| `test_two_quotas_in_the_same_scenario_are_audited_individually` | c | Índice por cota |
| `test_templates_tab_shows_only_snapshot_values_without_recalculating` | e | Aba somente snapshot |
| `test_templates_tab_distinguishes_error_empty_and_offers_retry` | e | Estados da aba |
| `test_templates_tab_is_read_only` | e | Somente leitura |
| `test_approval_is_blocked_when_page_commit_differs_from_server` | f | Commit versus health |
| `test_latest_skips_studies_without_audit_values` | e | Seleção `/latest` |
| `test_latest_never_returns_automobile_for_property_template` | e | Filtro de tipo de bem |
| `test_latest_distinguishes_error_from_empty` | e | Estados do endpoint |

Nenhum teste foi classificado como obsoleto nesta matriz. As falhas atuais de `/latest` são de contrato de integração da fatia (e), não foram removidas nem enfraquecidas. As falhas de valores ausentes pertencem às fatias (b)–(e); não são atribuídas à fatia (a).
