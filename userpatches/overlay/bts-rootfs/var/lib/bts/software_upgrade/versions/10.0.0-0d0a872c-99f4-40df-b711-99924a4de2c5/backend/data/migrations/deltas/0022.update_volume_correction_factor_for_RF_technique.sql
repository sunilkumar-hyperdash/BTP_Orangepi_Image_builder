-- Add default value for volume correction factor in technique_definition
-- Related to BTS-43 - BTS-23

-- Update RF
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.8
    )
where id = 'a6ff12cc-be4c-40f1-a15c-dbc6f77156ab';
