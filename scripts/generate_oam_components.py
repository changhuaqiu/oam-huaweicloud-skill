#!/usr/bin/env python3
"""
Generate OAM Component definitions from parsed Huawei Cloud resources.
Usage: python3 generate_oam_components.py --resources <json_file> --environment <env>
"""
import argparse
import json
from typing import Dict, List, Any
import yaml


ENVIRONMENT_TRAITS = {
    'dev': {
        'resource-labels': {
            'labels': {
                'env': 'dev',
                'cost-tracking': 'development',
            }
        },
        'resource-quota': {
            'cpu': '2',
            'memory': '4Gi',
        }
    },
    'test': {
        'resource-labels': {
            'labels': {
                'env': 'test',
                'cost-tracking': 'testing',
            }
        },
        'auto-scaling': {
            'minReplicas': 2,
            'maxReplicas': 4,
            'targetCPUUtilization': 70,
        }
    },
    'prod': {
        'resource-labels': {
            'labels': {
                'env': 'prod',
                'cost-tracking': 'production',
            }
        },
        'auto-scaling': {
            'minReplicas': 4,
            'maxReplicas': 10,
            'targetCPUUtilization': 60,
        },
        'backup-policy': {
            'enabled': True,
            'retentionDays': 30,
        }
    },
}


def generate_component(resource: Dict[str, Any], environment: str) -> Dict[str, Any]:
    """Generate OAM Component from Huawei Cloud resource."""
    oam_type = resource['oam_type']
    name = resource['name']
    properties = resource['config']

    # Convert terraform snake_case to camelCase for OAM
    oam_properties = {}
    for key, value in properties.items():
        camel_key = key.replace('_', ' ')  # Simple conversion
        oam_properties[camel_key] = value

    # Get environment-specific traits
    env_traits = ENVIRONMENT_TRAITS.get(environment, {})

    return {
        'apiVersion': 'core.oam.dev/v1beta1',
        'kind': 'Component',
        'metadata': {
            'name': name,
            'annotations': {
                'oam.dev/description': f"Huawei Cloud {oam_type}"
            }
        },
        'spec': {
            'type': oam_type,
            'properties': oam_properties,
            'traits': [
                {
                    'type': trait_type,
                    'properties': trait_config
                }
                for trait_type, trait_config in env_traits.items()
            ]
        }
    }


def generate_application(resources: List[Dict[str, Any]], environment: str,
                      app_name: str = 'my-app') -> Dict[str, Any]:
    """Generate OAM Application from list of resources."""
    components = [
        generate_component(resource, environment)
        for resource in resources
    ]

    return {
        'apiVersion': 'core.oam.dev/v1beta1',
        'kind': 'Application',
        'metadata': {
            'name': app_name,
            'annotations': {
                'oam.dev/environment': environment
            }
        },
        'spec': {
            'components': components
        }
    }


def generate_application_scope(environment: str, namespace: str = None) -> Dict[str, Any]:
    """Generate OAM ApplicationScope for environment."""
    env_quotas = {
        'dev': {'cpu': '10', 'memory': '20Gi'},
        'test': {'cpu': '20', 'memory': '40Gi'},
        'prod': {'cpu': '50', 'memory': '100Gi'},
    }

    scope = {
        'apiVersion': 'core.oam.dev/v1alpha2',
        'kind': 'ApplicationScope',
        'metadata': {
            'name': f'{environment}-scope'
        },
        'spec': {
            'env': {
                'name': environment,
                'namespace': namespace or environment
            },
            'resourceQuota': env_quotas.get(environment, {})
        }
    }

    return scope


def main():
    parser = argparse.ArgumentParser(description='Generate OAM components')
    parser.add_argument('--resources', required=True,
                       help='Path to resources JSON file')
    parser.add_argument('--environment', required=True,
                       choices=['dev', 'test', 'prod'],
                       help='Target environment')
    parser.add_argument('--output-dir', default='./oam-app',
                       help='Output directory')
    parser.add_argument('--app-name', default='my-app',
                       help='Application name')
    args = parser.parse_args()

    # Load resources
    with open(args.resources) as f:
        resources = json.load(f)

    # Create output directory
    from pathlib import Path
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True, parents=True)
    (output_dir / 'components').mkdir(exist_ok=True)
    (output_dir / 'environments').mkdir(exist_ok=True)

    # Generate individual components
    for resource in resources:
        component = generate_component(resource, args.environment)
        component_file = output_dir / 'components' / f"{resource['name']}.yaml"
        with open(component_file, 'w') as f:
            yaml.dump(component, f, default_flow_style=False)

    # Generate main application
    application = generate_application(resources, args.environment, args.app_name)
    with open(output_dir / 'application.yaml', 'w') as f:
        yaml.dump(application, f, default_flow_style=False)

    # Generate application scope
    app_scope = generate_application_scope(args.environment)
    with open(output_dir / 'environments' / f'{args.environment}-scope.yaml', 'w') as f:
        yaml.dump(app_scope, f, default_flow_style=False)

    print(f"Generated OAM application for {args.environment} environment")
    print(f"Output directory: {output_dir}")
    print(f"Components: {len(resources)}")


if __name__ == '__main__':
    main()
