-- Update all techniques with cuvette carryover
update main.technique_definition
set body = json_insert(body,
    '$.cuvette_carryover',
    json('{"18":
            {"carryover_movement": "DISABLED", "forward_steps_correction": 0, "backward_steps_correction": 0},
           "32":
            {"carryover_movement": "DISABLED", "forward_steps_correction": 0, "backward_steps_correction": 0}
          }')
    )