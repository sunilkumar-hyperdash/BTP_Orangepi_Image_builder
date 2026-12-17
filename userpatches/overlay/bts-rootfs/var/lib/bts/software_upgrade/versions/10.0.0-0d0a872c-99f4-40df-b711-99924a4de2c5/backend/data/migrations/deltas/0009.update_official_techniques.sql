-- Update FRUCTOSAMINE
update main.technique_definition
set body = json_replace(body,
    '$.factor_range', null
    )
where id = '3c0463ad-b632-406a-ad18-78cc7198bceb';

-- Update ZINC SER
update main.technique_definition
set body = json_replace(body,
    '$.factor_range', null
    )
where id = '61e46fca-eda3-490b-91f0-de889260b0b8';

-- Update CARBON DIOXIDE
update main.technique_definition
set body = json_replace(body,
    '$.factor_range', null
    )
where id = '6578e0d3-03db-4de2-96ed-9842f448f8af';

-- Update AMMONIA
update main.technique_definition
set body = json_replace(body,
    '$.factor_range', null
    )
where id = '766373a4-1610-409c-b718-7b9fa1a0db55';


-- CHOLESTEROL LDL DIRECT
update main.technique_definition
set body = json_replace(body,
    '$.factor_range.lower_limit', "300",
    '$.factor_range.upper_limit', "700"
    )
where id = '8c4747e1-9b9f-44cb-afab-dd17995c455a';


-- Update UIBC
update main.technique_definition
set body = json_replace(body,
    '$.blank_upper_limit', 0.5,
    '$.reaction_type', "DECREASING"
    )
where id = '524fc64a-62f3-4e28-a532-33037a6694d1';

-- Update RF
update main.technique_definition
set body = json_replace(body,
    '$.blank_upper_limit', 0.6,
    '$.detection_limit', 3.4,
    '$.incubation_time', 0,
    '$.linearity_limit', 175,
    '$.measure_type', "DIFFERENTIAL",
    '$.normal_maximum_value', 14.0,
    '$.reading_time', 0,
    '$.reading_wavelength', 535
    )
where id = 'a6ff12cc-be4c-40f1-a15c-dbc6f77156ab';

-- Update ETHANOL
update main.technique_definition
set body = json_replace(body,
    '$.blank', 'DISABLED',
    '$.incubation_time', 30,
    '$.measure_type', 'FIXED_TIME',
    '$.reading_time', 240
    )
where id = 'ae9f9690-58c8-412b-93cf-6ca738158f59';

-- Update BILIRUBIN TOTAL
update main.technique_definition
set body = json_replace(body,
    '$.blank_upper_limit', 0.09
    )
where id = 'e4cc2389-eb52-44de-a705-35726ca80f20';


-- Update PROTEIN URINE
update main.technique_definition
set body = json_replace(body,
    '$.factor_range.lower_limit', "2000",
    '$.factor_range.upper_limit', "4000"
    )
where id = '4e7293b5-a7a8-4b51-86fe-c80039da151b';



-- Logical Delete KAPPA
update main.technique_definition
set body = json_replace(body,
    '$.deleted', json('true')
    )
where id = '978598be-3dc2-4207-a6ce-9b4393494c68';

-- Logical Delete LAMBDA
update main.technique_definition
set body = json_replace(body,
    '$.deleted', json('true')
    )
where id = 'dda8f474-1260-4af4-b57c-2f04b80cfa70';


-- Logical Delete BILIRUBIN TOTAL DPD
update main.technique_definition
set body = json_replace(body,
    '$.deleted', json('true')
    )
where id = 'a5e81fb8-c6d3-4c13-a993-17844c6918e3';


-- Logical Delete BILIRUBIN DIRECT DPD
update main.technique_definition
set body = json_replace(body,
    '$.deleted', json('true')
    )
where id = 'e2c46666-a102-42ea-869c-f552cef4db16';

