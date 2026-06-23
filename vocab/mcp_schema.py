#!/usr/bin/env python3
"""
MCP Schema Validation Module

This module provides validation for MCP registry entries using both:
1. JSON Schema (from schema/mcp.schema.json)
2. Controlled vocabulary (from vocab/*.yaml files)
"""

import os
import json
import yaml
from typing import Dict, Any, List, Optional
from pathlib import Path


class MCPEntrySchema:
    def __init__(self, schema_data: Dict[str, Any], vocab_dir: str):
        self.schema = schema_data
        self.vocab_dir = vocab_dir
        self.vocabularies = self._load_vocabularies()
        
    def _load_vocabularies(self) -> Dict[str, Any]:
        """Load all controlled vocabulary files from vocab directory"""
        vocabularies = {}
        
        # Load each vocabulary file
        vocab_files = [
            "mcp-archetypes.yaml",
            "data-domains.yaml", 
            "capability-levels.yaml",
            "provenance-levels.yaml",
            "primary-modes.yaml",
            "incident-tags.yaml",
            "mcp-tiers.yaml"
        ]
        
        for vocab_file in vocab_files:
            file_path = os.path.join(self.vocab_dir, vocab_file)
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        vocab_data = yaml.safe_load(f)
                    vocab_name = vocab_file.replace('.yaml', '')
                    vocabularies[vocab_name] = vocab_data
                except (yaml.YAMLError, IOError) as e:
                    print(f"Warning: Could not load vocabulary {vocab_file}: {e}")
        
        return vocabularies
    
    def validate(self, entry_data: Dict[str, Any], filename: str = "unknown") -> List[str]:
        """Validate an MCP entry against both schema and vocabulary"""
        errors = []
        
        # First validate against JSON schema structure
        errors.extend(self._validate_schema_structure(entry_data, filename))
        
        # Then validate against controlled vocabulary
        errors.extend(self._validate_vocabulary(entry_data, filename))
        
        return errors
    
    def _validate_schema_structure(self, entry_data: Dict[str, Any], filename: str) -> List[str]:
        """Validate entry structure against JSON schema"""
        errors = []
        
        # Check required fields
        required_fields = self.schema.get('required', [])
        for field in required_fields:
            if field not in entry_data:
                errors.append(f"{filename}: Missing required field '{field}'")
        
        # Check field types (simplified validation)
        properties = self.schema.get('properties', {})
        for field, field_schema in properties.items():
            if field in entry_data:
                expected_type = field_schema.get('type')
                actual_value = entry_data[field]
                
                if expected_type == 'string' and not isinstance(actual_value, str):
                    errors.append(f"{filename}: Field '{field}' should be string, got {type(actual_value).__name__}")
                elif expected_type == 'object' and not isinstance(actual_value, dict):
                    errors.append(f"{filename}: Field '{field}' should be object, got {type(actual_value).__name__}")
                elif expected_type == 'array' and not isinstance(actual_value, list):
                    errors.append(f"{filename}: Field '{field}' should be array, got {type(actual_value).__name__}")
                elif expected_type == 'boolean' and not isinstance(actual_value, bool):
                    errors.append(f"{filename}: Field '{field}' should be boolean, got {type(actual_value).__name__}")
        
        return errors
    
    def _validate_vocabulary(self, entry_data: Dict[str, Any], filename: str) -> List[str]:
        """Validate entry against controlled vocabulary"""
        errors = []
        
        # Check archetype against vocabulary
        if 'relationships' in entry_data and 'ecosystem' in entry_data['relationships']:
            ecosystem = entry_data['relationships']['ecosystem']
            if 'archetype' in ecosystem:
                archetype = ecosystem['archetype']
                valid_archetypes = self._get_valid_archetypes()
                if archetype not in valid_archetypes:
                    errors.append(f"{filename}: Invalid archetype '{archetype}'. Valid values: {', '.join(valid_archetypes)}")
        
        # Check provenance level
        if 'provenance' in entry_data and 'level' in entry_data['provenance']:
            provenance_level = entry_data['provenance']['level']
            valid_levels = self._get_valid_provenance_levels()
            if provenance_level not in valid_levels:
                errors.append(f"{filename}: Invalid provenance level '{provenance_level}'. Valid values: {', '.join(valid_levels)}")
        
        # Check capability level if present in classification
        if 'status' in entry_data and 'maturity' in entry_data['status']:
            maturity = entry_data['status']['maturity']
            valid_maturity = ['experimental', 'advanced', 'production', 'deprecated']
            if maturity not in valid_maturity:
                errors.append(f"{filename}: Invalid maturity level '{maturity}'. Valid values: {', '.join(valid_maturity)}")
        
        return errors
    
    def _get_valid_archetypes(self) -> List[str]:
        """Get list of valid MCP archetypes from vocabulary"""
        if 'mcp-archetypes' in self.vocabularies:
            archetypes_data = self.vocabularies['mcp-archetypes']
            # Handle both direct keys and nested under 'mcp_archetypes' key
            if 'mcp_archetypes' in archetypes_data:
                return list(archetypes_data['mcp_archetypes'].keys())
            else:
                return list(archetypes_data.keys())
        return []
    
    def _get_valid_provenance_levels(self) -> List[str]:
        """Get list of valid provenance levels from vocabulary"""
        if 'provenance-levels' in self.vocabularies:
            provenance_data = self.vocabularies['provenance-levels']
            # Handle both direct keys and nested under 'provenance_levels' key
            if 'provenance_levels' in provenance_data:
                return list(provenance_data['provenance_levels'].keys())
            else:
                return list(provenance_data.keys())
        return []


def load_schema_from_json(schema_path: str) -> Dict[str, Any]:
    """Load JSON schema from file"""
    try:
        with open(schema_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        raise Exception(f"Could not load schema from {schema_path}: {e}")


def create_schema_validator(schema_json_path: str, vocab_dir: str) -> MCPEntrySchema:
    """Create a schema validator instance"""
    schema_data = load_schema_from_json(schema_json_path)
    return MCPEntrySchema(schema_data, vocab_dir)