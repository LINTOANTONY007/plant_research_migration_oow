# Run with:
# python odoo-bin shell -c conf/odoo.conf -d <database> < get_model_table_map.py
# python odoo-bin shell -c conf/curq_odoo_1 -d plant_research_migrated_test_01 < get_model_table_map.py

import pprint

model_table_dict = {
    model_name: model_obj._table
    for model_name, model_obj in env.registry.models.items()
    if not model_obj._abstract and not model_obj._transient and model_obj._auto
}

output_file = 'model_table_map.txt'

with open(output_file, 'w') as f:
    pprint.pprint(model_table_dict, stream=f)

print(f"Done! {len(model_table_dict)} models written to '{output_file}'")
