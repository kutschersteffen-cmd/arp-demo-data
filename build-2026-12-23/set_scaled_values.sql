-- The change of set_scaled_values.py for a database that is already loaded: psql <dsn> -f set_scaled_values.sql
-- A second run changes nothing.
begin;

update field_observations set canonical_value = (value #>> '{}')::numeric, scale_applied = 1
where run_id = 'extraction_ab475b6f3b99' and field_id in ('tp_h_target_year', 'tp_h_target_pct') and scale_applied = 1000000;

update company_facts f set canonical_value = o.canonical_value
from field_observations o
where o.id = f.observation_id and o.run_id = 'extraction_ab475b6f3b99'
  and f.field_id in ('tp_h_target_year', 'tp_h_target_pct') and f.canonical_value <> o.canonical_value;

update review_items set payload = jsonb_set(jsonb_set(payload, '{field,canonical_value}', payload #> '{field,value}'), '{field,scale_applied}', '1.0')
where run_id = 'extraction_ab475b6f3b99' and payload #>> '{field,field_id}' in ('tp_h_target_year', 'tp_h_target_pct')
  and (payload #>> '{field,scale_applied}')::numeric = 1000000;

update run_results r set result = jsonb_set(r.result, '{fields}', (
    select jsonb_agg(case when f ->> 'field_id' in ('tp_h_target_year', 'tp_h_target_pct') and (f ->> 'scale_applied')::numeric = 1000000
                          then f || jsonb_build_object('canonical_value', f -> 'value', 'scale_applied', 1.0) else f end order by n)
    from jsonb_array_elements(r.result -> 'fields') with ordinality as x(f, n)))
where run_id = 'extraction_ab475b6f3b99' and result_key in ('HEI', 'DOW');

commit;
