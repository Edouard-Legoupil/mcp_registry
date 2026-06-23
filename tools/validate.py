import os
import sys
from typing import List

# Add the project root to Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from vocab.mcp_schema import MCPEntrySchema
from tools.generate_index import RegistryIndexGenerator


def main() -> int:
    data_dir = os.path.join(os.path.dirname(__file__), "../entries")
    vocab_dir = os.path.join(os.path.dirname(__file__), "../vocab")

    generator = RegistryIndexGenerator(data_dir, vocab_dir)
    generator.load_schema()

    print("\n" + "="*60)
    print("Validating MCP Entries")
    print("="*60)

    errors = generator.validate_schema()

    if errors:
        print("\nValidation FAILED:")
        for err in errors:
            print(f"- {err}")
        return 1
    else:
        print("\nValidation PASSED: All entries conform to schema")
        return 0


if __name__ == "__main__":
    sys.exit(main())
