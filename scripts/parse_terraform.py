#!/usr/bin/env python3
"""
Parse Huawei Cloud Terraform resources for OAM conversion.
Usage: python3 parse_terraform.py --file <terraform_file>
"""
import argparse
import re
from pathlib import Path
from typing import Dict, List, Any


HUAWICLOUD_RESOURCE_TYPES = {
    'huaweicloud_compute_instance': {
        'oam_type': 'huaweicloud-ecs-instance',
        'required': ['instance_type', 'image_id', 'vpc_id', 'subnet_id'],
        'optional': ['security_group_ids', 'availability_zone'],
    },
    'huaweicloud_rds_instance': {
        'oam_type': 'huaweicloud-rds-instance',
        'required': ['engine', 'engine_version', 'instance_type', 'vpc_id', 'subnet_id'],
        'optional': ['port', 'backup_strategy'],
    },
    'huaweicloud_lb_loadbalancer': {
        'oam_type': 'huaweicloud-elb',
        'required': ['type', 'vpc_id', 'subnet_id'],
        'optional': ['listeners', 'health_check'],
    },
    'huaweicloud_vpc': {
        'oam_type': 'huaweicloud-vpc',
        'required': ['cidr'],
        'optional': ['name', 'description'],
    },
    'huaweicloud_vpc_subnet': {
        'oam_type': 'huaweicloud-subnet',
        'required': ['vpc_id', 'cidr'],
        'optional': ['gateway_ip', 'name'],
    },
    'huaweicloud_networking_secgroup': {
        'oam_type': 'huaweicloud-security-group',
        'required': ['vpc_id'],
        'optional': ['name', 'rules'],
    },
    'huaweicloud_sfs_file_system': {
        'oam_type': 'huaweicloud-sfs',
        'required': ['size', 'vpc_id', 'availability_zone'],
        'optional': ['share_proto', 'name'],
    },
}


def parse_terraform_hcl(file_path: str) -> List[Dict[str, Any]]:
    """Parse Terraform HCL file and extract Huawei Cloud resources."""
    resources = []

    with open(file_path, 'r') as f:
        content = f.read()

    # Simple HCL parsing (for production, use hcl2 library)
    for resource_type, resource_info in HUAWICLOUD_RESOURCE_TYPES.items():
        pattern = rf'resource\s+"{resource_type}"\s+"(\w+)"\s+{{\s*([^}}]+)\s*}}'
        matches = re.finditer(pattern, content, re.MULTILINE | re.DOTALL)

        for match in matches:
            resource_name = match.group(1)
            resource_config = match.group(2)

            resources.append({
                'terraform_type': resource_type,
                'oam_type': resource_info['oam_type'],
                'name': resource_name,
                'config': parse_hcl_config(resource_config),
                'required': resource_info['required'],
                'optional': resource_info['optional'],
            })

    return resources


def parse_hcl_config(config: str) -> Dict[str, Any]:
    """Parse simple HCL configuration."""
    properties = {}

    # Extract key-value pairs
    for match in re.finditer(r'(\w+)\s*=\s*"(.*?)"', config):
        key = match.group(1)
        value = match.group(2)
        properties[key] = value

    # Extract lists
    for match in re.finditer(r'(\w+)\s*=\s*\[\s*([^\]]+)\]', config):
        key = match.group(1)
        value = match.group(2).strip()
        properties[key] = [v.strip() for v in value.split(',')]

    return properties


def validate_resources(resources: List[Dict[str, Any]]) -> List[str]:
    """Validate extracted resources and return errors."""
    errors = []

    for resource in resources:
        name = resource['name']
        oam_type = resource['oam_type']
        properties = resource['config']

        for required_prop in resource['required']:
            # Convert terraform snake_case to camelCase
            prop_key = required_prop.replace('_', '')
            if prop_key not in properties:
                errors.append(
                    f"Resource '{name}' ({oam_type}) "
                    f"missing required property: {required_prop}"
                )

    return errors


def main():
    parser = argparse.ArgumentParser(description='Parse Huawei Cloud Terraform resources')
    parser.add_argument('--file', required=True,
                       help='Path to Terraform HCL file')
    parser.add_argument('--output', default='resources.json',
                       help='Output JSON file')
    args = parser.parse_args()

    # Parse Terraform file
    resources = parse_terraform_hcl(args.file)

    # Validate resources
    errors = validate_resources(resources)
    if errors:
        print("Validation errors found:")
        for error in errors:
            print(f"  - {error}")
        return

    # Output results
    import json
    with open(args.output, 'w') as f:
        json.dump(resources, f, indent=2)

    print(f"Parsed {len(resources)} Huawei Cloud resources")
    print(f"Output: {args.output}")


if __name__ == '__main__':
    main()
