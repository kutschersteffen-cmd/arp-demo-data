-- The companies other companies absorbed (`arp db companies merge`): each survivor holds MERGED_INTO=<their id>.
-- Run only after checking that no table refers to them any more (2026-12-21: none did, uuid, text and jsonb columns scanned).
delete from companies where id::text in (select lower(value) from company_identifiers where scheme = 'MERGED_INTO');
