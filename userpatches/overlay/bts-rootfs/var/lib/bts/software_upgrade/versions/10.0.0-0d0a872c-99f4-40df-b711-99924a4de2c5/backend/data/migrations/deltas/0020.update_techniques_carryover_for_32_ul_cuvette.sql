-- Activate carryover movement for 32 ul cuvette
-- AST/GOT
update main.technique_definition
set body = json_replace(body,
    '$.cuvette_carryover',
    json('{"18":
            {"carryover_movement": "DISABLED", "forward_steps_correction": 0, "backward_steps_correction": 0},
           "32":
            {"carryover_movement": "ENABLED", "forward_steps_correction": 35, "backward_steps_correction": 35}
          }')
    )
where id = '190d0a04-2802-4463-900d-68827f807d1c';

-- ALT/GPT
update main.technique_definition
set body = json_replace(body,
    '$.cuvette_carryover',
    json('{"18":
            {"carryover_movement": "DISABLED", "forward_steps_correction": 0, "backward_steps_correction": 0},
           "32":
            {"carryover_movement": "ENABLED", "forward_steps_correction": 35, "backward_steps_correction": 35}
          }')
    )
where id = 'f9ba6e8c-178f-46c0-b4db-041fe731e8de';

-- UREA UV
update main.technique_definition
set body = json_replace(body,
    '$.cuvette_carryover',
    json('{"18":
            {"carryover_movement": "DISABLED", "forward_steps_correction": 0, "backward_steps_correction": 0},
           "32":
            {"carryover_movement": "ENABLED", "forward_steps_correction": 35, "backward_steps_correction": 35}
          }')
    )
where id = 'f22f8416-07dd-4c33-ba7f-76a5c96df5ca';

-- UREA UV URI
update main.technique_definition
set body = json_replace(body,
    '$.cuvette_carryover',
    json('{"18":
            {"carryover_movement": "DISABLED", "forward_steps_correction": 0, "backward_steps_correction": 0},
           "32":
            {"carryover_movement": "ENABLED", "forward_steps_correction": 35, "backward_steps_correction": 35}
          }')
    )
where id = '596b3152-c0f8-4336-ab2f-ea033eaac850';

-- GGT
update main.technique_definition
set body = json_replace(body,
    '$.cuvette_carryover',
    json('{"18":
            {"carryover_movement": "DISABLED", "forward_steps_correction": 0, "backward_steps_correction": 0},
           "32":
            {"carryover_movement": "ENABLED", "forward_steps_correction": 35, "backward_steps_correction": 35}
          }')
    )
where id = '4a68d067-b7f9-428b-8bc6-5f45088d87f1';
