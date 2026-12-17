-- Update integration_time in device_parameters to be in microseconds

UPDATE device_parameters
SET body = json_set(
    body,
    '$.led_setup[0].parameters.integration_time',
    json_extract(body, '$.led_setup[0].parameters.integration_time') * 1000
)
WHERE json_extract(body, '$.led_setup[0].parameters.integration_time') IS NOT NULL;

UPDATE device_parameters
SET body = json_set(
    body,
    '$.led_setup[1].parameters.integration_time',
    json_extract(body, '$.led_setup[1].parameters.integration_time') * 1000
)
WHERE json_extract(body, '$.led_setup[1].parameters.integration_time') IS NOT NULL;

UPDATE device_parameters
SET body = json_set(
    body,
    '$.led_setup[2].parameters.integration_time',
    json_extract(body, '$.led_setup[2].parameters.integration_time') * 1000
)
WHERE json_extract(body, '$.led_setup[2].parameters.integration_time') IS NOT NULL;

UPDATE device_parameters
SET body = json_set(
    body,
    '$.led_setup[3].parameters.integration_time',
    json_extract(body, '$.led_setup[3].parameters.integration_time') * 1000
)
WHERE json_extract(body, '$.led_setup[3].parameters.integration_time') IS NOT NULL;

UPDATE device_parameters
SET body = json_set(
    body,
    '$.led_setup[4].parameters.integration_time',
    json_extract(body, '$.led_setup[4].parameters.integration_time') * 1000
)
WHERE json_extract(body, '$.led_setup[4].parameters.integration_time') IS NOT NULL;

UPDATE device_parameters
SET body = json_set(
    body,
    '$.led_setup[5].parameters.integration_time',
    json_extract(body, '$.led_setup[5].parameters.integration_time') * 1000
)
WHERE json_extract(body, '$.led_setup[5].parameters.integration_time') IS NOT NULL;

UPDATE device_parameters
SET body = json_set(
    body,
    '$.led_setup[6].parameters.integration_time',
    json_extract(body, '$.led_setup[6].parameters.integration_time') * 1000
)
WHERE json_extract(body, '$.led_setup[6].parameters.integration_time') IS NOT NULL;

UPDATE device_parameters
SET body = json_set(
    body,
    '$.led_setup[7].parameters.integration_time',
    json_extract(body, '$.led_setup[7].parameters.integration_time') * 1000
)
WHERE json_extract(body, '$.led_setup[7].parameters.integration_time') IS NOT NULL;