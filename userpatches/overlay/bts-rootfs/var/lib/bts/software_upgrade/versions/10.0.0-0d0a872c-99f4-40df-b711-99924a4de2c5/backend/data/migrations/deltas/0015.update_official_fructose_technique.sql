-- Update FRUCTOSE
update main.technique_definition
set body = json_replace(body,
    '$.reading_mode', "BICHROMATIC",
    '$.reference_reading_wavelength', 670
    )
where id = '9613115b-0b78-447b-bb86-dac7b3920345';