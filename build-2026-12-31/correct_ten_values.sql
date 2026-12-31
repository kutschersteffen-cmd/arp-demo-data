-- The change of correct_ten_values.py for a database that is already loaded: psql <dsn> -f correct_ten_values.sql
-- A second run changes nothing.
begin;

update field_observations set canonical_value = canonical_value * 1000000, canonical_unit = 'EUR', unit = 'EUR million', scale_applied = 1000000
where run_id = 'extraction_bfd585c1f692' and field_id = 'tc_lowcarbon_capex' and canonical_unit = 'in €m';

update company_facts f set canonical_value = o.canonical_value, canonical_unit = o.canonical_unit
from field_observations o
where o.id = f.observation_id and o.run_id = 'extraction_bfd585c1f692' and f.canonical_unit = 'in €m';

update review_items set payload = jsonb_set(payload, '{field}', (payload -> 'field') || jsonb_build_object('unit', 'EUR million',
    'canonical_unit', 'EUR', 'scale_applied', 1000000.0, 'canonical_value', (payload #>> '{field,canonical_value}')::numeric * 1000000))
where run_id = 'extraction_bfd585c1f692' and payload #>> '{field,unit}' = 'in €m';

update run_results r set result = jsonb_set(r.result, '{fields}', (
    select jsonb_agg(case when f ->> 'unit' = 'in €m' then f || jsonb_build_object('unit', 'EUR million', 'canonical_unit', 'EUR',
        'scale_applied', 1000000.0, 'canonical_value', (f ->> 'canonical_value')::numeric * 1000000) else f end order by n)
    from jsonb_array_elements(r.result -> 'fields') with ordinality as x(f, n)))
where run_id = 'extraction_bfd585c1f692' and result @> '{"fields": [{"unit": "in €m"}]}';

-- "No evidence of this activity was found": uncertain, not a confident no
create temp table unread on commit drop as
select id, company_id from run_results
where run_id = 'theme_8990bf15d12a' and result #>> '{company_matches,0,verdict}' = 'exclude'
  and result #>> '{company_matches,0,adjudicator_rationale}' = 'No evidence of this activity was found in the available documents.'
  -- a verdict that a person decided stays as it is
  and not exists (select 1 from company_facts f join field_observations o on o.id = f.observation_id
                  where o.run_id = 'theme_8990bf15d12a' and o.company_id = run_results.company_id
                    and (f.decision_id is not null or f.status <> 'auto_accepted'));

update company_facts f set value = jsonb_set(f.value, '{verdict}', '"uncertain"')
from field_observations o, unread u
where o.id = f.observation_id and o.run_id = 'theme_8990bf15d12a' and o.company_id = u.company_id and f.value ->> 'verdict' = 'exclude';

update field_observations o set value = jsonb_set(o.value, '{verdict}', '"uncertain"'), confidence = 0
from unread u where o.run_id = 'theme_8990bf15d12a' and o.company_id = u.company_id and o.value ->> 'verdict' = 'exclude';

update company_theme_exposures e set verdict = 'uncertain'
from unread u where e.run_id = 'theme_8990bf15d12a' and e.company_id = u.company_id and e.verdict = 'exclude';

update run_results r set result = jsonb_set(jsonb_set(r.result, '{company_matches,0,verdict}', '"uncertain"'), '{company_matches,0,confidence}', '0.0')
from unread u where u.id = r.id;

commit;
