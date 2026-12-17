-- Correct adjustment constant for CREATININE technique
-- Related to UBC-65

-- Update RF
update main.technique_definition
set body = json_replace(body,
    '$.adjustment_constant', -0.237
    )
where id = 'f75e8746-e1f4-4ba4-a62c-2cbdbcddd65f';
