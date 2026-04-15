import json
import yaml
import os
from jsonschema import validate, RefResolver

def validate_jsonld(sample_path, schema_path, base_spec_path):
    print(f"Validating {sample_path} against {schema_path}...")
    
    with open(sample_path, 'r') as f:
        instance = json.load(f)
    
    with open(schema_path, 'r') as f:
        schema = json.load(f)
        
    with open(base_spec_path, 'r') as f:
        base_spec = yaml.safe_load(f)
        
    # The spec uses 'openadr3.yaml#/components/schemas/...'
    # We'll use absolute paths for the store to ensure resolution
    extracted_dir = os.path.dirname(schema_path)
    
    # Store schema collegaue files for local resolution
    store = {
        f"https://india-energy-stack.github.io/schemas/{os.path.basename(schema_path)}": schema,
        f"file://{os.path.abspath(os.path.join(extracted_dir, '..', 'openadr3.yaml'))}": base_spec,
        "openadr3.yaml": base_spec
    }
    
    # Simple workaround for referencing colleague files: 
    # add them to the store as well if they exist
    for f_name in os.listdir(extracted_dir):
        if f_name.endswith(".schema.json"):
            with open(os.path.join(extracted_dir, f_name), 'r') as f_obj:
                store[f_name] = json.load(f_obj)

    resolver = RefResolver(base_uri=f"file://{os.path.abspath(extracted_dir)}/", referrer=schema, store=store)
    
    try:
        validate(instance=instance, schema=schema, resolver=resolver)
        print(f"SUCCESS: {sample_path} is valid.")
    except Exception as e:
        print(f"FAILURE: {sample_path} failed validation.")
        print(e)

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(current_dir, "..")
    
    # 1. Validate Telemetry Report
    validate_jsonld(
        os.path.join(project_root, "examples", "telemetry_report_example.jsonld"),
        os.path.join(current_dir, "extracted", "IES_Report.schema.json"),
        os.path.join(current_dir, "openadr3.yaml")
    )
    
    # 2. Validate Tariff Specification
    validate_jsonld(
        os.path.join(project_root, "examples", "tariff_specification_example.jsonld"),
        os.path.join(current_dir, "extracted", "IES_Program.schema.json"),
        os.path.join(current_dir, "openadr3.yaml")
    )
