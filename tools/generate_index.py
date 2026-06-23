import os
import re
import json
from typing import Dict, Any, Optional, List
from datetime import datetime

import yaml

# Add vocab directory to Python path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from vocab.mcp_schema import MCPEntrySchema, create_schema_validator


class RegistryIndexGenerator:
    def __init__(self, data_dir: str, vocab_dir: str):
        self.data_dir = data_dir
        self.vocab_dir = vocab_dir
        self.index: Dict[str, Any] = {
            "version": "0.0.1",
            "generated": datetime.utcnow().isoformat() + "Z",
            "total_entries": 0,
            "by_archetype": {},
            "by_domain": {},
            "by_capability": {
                "high": [],
                "medium": [],
                "low": [],
            },
            "entries": [],
        }
        self.schema: MCPEntrySchema

    def load_schema(self) -> None:
        schema_path = os.path.join("schema", "mcp.schema.json")
        self.schema = create_schema_validator(schema_path, self.vocab_dir)
        print(f"Loaded MCP schema from {schema_path}")

    def load_entries(self) -> None:
        for filename in os.listdir(self.data_dir):
            if filename.endswith(".yaml"):
                filepath = os.path.join(self.data_dir, filename)
                print(f"Loading entry: {filename}")
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        entry = yaml.safe_load(f)
                    self.process_entry(entry, filename)
                except yaml.YAMLError as e:
                    print(f"YAML error in {filename}: {e}")
                except Exception as e:
                    print(f"Error processing {filename}: {e}")

    def process_entry(self, entry: Dict[str, Any], filename: str) -> None:
        if "id" not in entry:
            entry["id"] = filename.replace(".yaml", "")

        id_slug = entry["id"].replace("-", "_").lower()

        # Build citation
        entry["citation"] = self._build_citation(entry, filename)

        # Add to index
        self.index["entries"].append(entry)
        self.index["total_entries"] += 1

        self._index_by_archetype(entry, id_slug)
        self._index_by_domain(entry, id_slug)
        self._index_by_capability(entry, id_slug)

    def _build_citation(self, entry: Dict[str, Any], filename: str) -> str:
        repo_url = entry.get("repository", "")
        owner = entry.get("owner", {}).get("maintainer", "")
        name = entry.get("name", "")
        return f"{name} (owner: {owner}, repo: {repo_url})".strip()

    def _index_by_archetype(self, entry: Dict[str, Any], id_slug: str) -> None:
        try:
            archetype = entry["relationships"]["ecosystem"]["archetype"]
            if archetype not in self.index["by_archetype"]:
                self.index["by_archetype"][archetype] = []

            entry_ref = {
                "id": entry["id"],
                "title": entry.get("name", "Unknown"),
                "description": entry.get("description", "")[:100],
                "url": entry.get("repository", ""),
            }
            self.index["by_archetype"][archetype].append(entry_ref)
        except KeyError:
            print(f"Entry {id_slug} missing relationships.ecosystem.archetype")

    def _index_by_domain(self, entry: Dict[str, Any], id_slug: str) -> None:
        try:
            # Try to get domain from data_source coverage
            domains = entry.get("data_source", {}).get("coverage", {}).get("domains", [])
            if domains:
                for domain in domains:
                    domain_key = domain.replace(" ", "_").lower()
                    if domain_key not in self.index["by_domain"]:
                        self.index["by_domain"][domain_key] = []

                    entry_ref = {
                        "id": entry["id"],
                        "title": entry.get("name", "Unknown"),
                    }
                    self.index["by_domain"][domain_key].append(entry_ref)
        except Exception as e:
            print(f"Entry {id_slug} domain indexing error: {e}")

    def _index_by_capability(self, entry: Dict[str, Any], id_slug: str) -> None:
        try:
            # Determine capability level based on status.maturity
            maturity = entry.get("status", {}).get("maturity", "")
            
            # Map maturity to capability level
            if "advanced" in maturity or "production" in maturity:
                level = "high"
            elif "experimental" in maturity:
                level = "medium"
            else:
                level = "low"
            
            if level not in self.index["by_capability"]:
                print(f"Unknown capability level in {id_slug}: {level}")
                return

            entry_ref = {
                "id": entry["id"],
                "title": entry.get("name", "Unknown"),
                "description": entry.get("description", "")[:100],
            }
            self.index["by_capability"][level].append(entry_ref)
        except Exception as e:
            print(f"Entry {id_slug} capability indexing error: {e}")

    def validate_schema(self) -> List[str]:
        errors: List[str] = []
        
        for filename in os.listdir(self.data_dir):
            if not filename.endswith(".yaml"):
                continue

            filepath = os.path.join(self.data_dir, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    raw_data = yaml.safe_load(f)
                errors.extend(
                    self.schema.validate(raw_data, filename=filename)
                )
            except yaml.YAMLError as e:
                errors.append(f"{filename}: YAML error - {e}")
            except Exception as e:
                errors.append(f"{filename}: Unexpected error - {e}")

        if not errors:
            print("All entries validate against schema")
        else:
            print(f"Found {len(errors)} validation errors:")
            for err in errors:
                print(f"- {err}")

        return errors

    def generate_markdown(self) -> str:
        md = []

        md.append("# MCP Registry Index")
        md.append(f"_Generated: {self.index['generated']}_")
        md.append(f"_Total entries: {self.index['total_entries']}_")
        md.append("")

        # Capability sections
        for level in ["high", "medium", "low"]:
            md.append(f"## Capability Level: {level.upper()}")
            md.append("")
            entries = self.index["by_capability"].get(level, [])
            if entries:
                for entry in entries:
                    md.append(f"- [{entry['title']}](#{entry['id']})")
                    md.append(f"  {entry['description']}")
                md.append("")
            else:
                md.append("_No entries at this level._")
                md.append("")

        # Domain sections
        md.append("# By Domain")
        md.append("")
        for domain, entries in sorted(self.index["by_domain"].items()):
            md.append(f"## {domain.replace('_', ' ').title()}")
            md.append("")
            for entry in entries:
                md.append(f"- [{entry['title']}](#{entry['id']})")
            md.append("")

        # Archetype sections
        md.append("# By Archetype")
        md.append("")
        for archetype, entries in sorted(self.index["by_archetype"].items()):
            md.append(f"## {archetype.replace('_', ' ').title()}")
            md.append("")
            for entry in entries:
                md.append(f"- [{entry['title']}](#{entry['id']})")
            md.append("")

        return "\n".join(md)