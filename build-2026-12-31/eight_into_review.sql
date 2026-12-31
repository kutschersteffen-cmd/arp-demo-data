-- The eight companies that correct_ten_values.sql made "uncertain" wait for a person, as v2 does it for every uncertain verdict:
-- psql <dsn> -f correct_ten_values.sql, then this file. A second run changes nothing; a verdict a person decided stays as it is.
begin;

create temp table waiting on commit drop as
select r.id as result_id, f.id as fact_id, o.id as observation_id, o.company_id, r.result #> '{company_matches,0}' as match
from run_results r
join field_observations o on o.run_id = r.run_id and o.company_id = r.company_id
join company_facts f on f.observation_id = o.id
where r.run_id = 'theme_8990bf15d12a' and f.status = 'auto_accepted' and f.decision_id is null and f.value ->> 'verdict' = 'uncertain'
  and r.result #>> '{company_matches,0,adjudicator_rationale}' = 'No evidence of this activity was found in the available documents.';

update company_facts f set status = 'pending_review' from waiting w where f.id = w.fact_id;
update field_observations o set route = 'review' from waiting w where o.id = w.observation_id;
update run_results r set result = jsonb_set(r.result, '{company_matches,0,flagged_for_review}', 'true') from waiting w where r.id = w.result_id;

with added as (
  insert into review_items (run_id, company_id, item_key, observation_id, state, queued_at, payload)
  select 'theme_8990bf15d12a', company_id, key, observation_id, 'pending', '2026-12-31 06:40:00+00',
         match || jsonb_build_object('item_key', key, 'flagged_for_review', true, 'queued_at', '2026-12-31T06:40:00+00:00')
  from (select *, (match ->> 'company_id') || ':' || (match ->> 'activity_id') as key from waiting) w order by observation_id
  returning id, observation_id)
insert into review_item_observations (review_item_id, observation_id) select id, observation_id from added;

update runs set review_count = review_count + (select count(*) from waiting)
where run_id = 'theme_8990bf15d12a' and exists (select 1 from waiting);

commit;
