-- Add default value for volume correction factor in technique_definition
-- Related to BTS-43 - BTS-23

-- Update CREATININE ENZ
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.75
    )
where id = '02dd791c-176d-4e6e-a393-fc89164c45dc';

-- Update CREATININE ENZ URI
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.75
    )
where id = '1a094b39-191e-41f4-aa1f-334bec5e37aa';

-- Update OXALATE
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.81
    )
where id = '1514cf9f-966b-4076-930d-7ac2fdf03044';

-- Update UIBC
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.83
    )
where id = '524fc64a-62f3-4e28-a532-33037a6694d1';

-- Update APO A-I
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.8
    )
where id = '70a639d3-a74f-4ab1-a108-694259a42f25';

-- Update APO B
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.8
    )
where id = 'd45739fe-cae2-4e65-992a-e788738637db';

-- Update CHOLESTEROL HDL DIRECT
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.75
    )
where id = '2cca9131-f610-484b-bbce-61d3a3927f86';

-- Update CHOLESTEROL LDL DIRECT
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.75
    )
where id = '8c4747e1-9b9f-44cb-afab-dd17995c455a';

-- Update AMMONIA
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.78
    )
where id = '766373a4-1610-409c-b718-7b9fa1a0db55';

-- Update COPPER SERUM
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.8
    )
where id = '21470ede-b70c-4a9d-a063-c3b93648a3f7';

-- Update COPPER URINE
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.8
    )
where id = '1b327c91-823c-4257-b471-384a85f36a13';

-- Update HAPTOGLOBIN
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.8
    )
where id = '7f21e5ab-8dbe-42c7-89f2-595f10b4d85d';

-- Update NEFA - NON-ESTERIFIED FATTY ACIDS
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.75
    )
where id = 'f17599b6-3d81-458e-ae13-4970c0a2ec5c';

-- Update CHOLESTEROL HDL DIRECT (TOOS)
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.75
    )
where id = '0be98e2b-bf0c-4dd5-8e60-8438df4d5a6f';

-- Update CHOLESTEROL LDL DIRECT (TOOS)
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.75
    )
where id = '694dff40-d076-4e59-8576-2ca50348aa7b';

-- Update CERULOPLASMIN
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.74
    )
where id = '33d58c6c-f7ad-45a0-b98a-141f34f5497e';

-- Update beta-HYDROXYBUTYRATE
update main.technique_definition
set body = json_replace(body,
    '$.volume_correction_factor', 0.8
    )
where id = '902dc420-1f41-4acd-8725-231092e8c218';