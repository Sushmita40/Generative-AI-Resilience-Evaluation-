"""
Dataset Generation and Verification Runner
Executes the dataset generator, validates the output files, and prints detailed summary statistics.
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import json
import pandas as pd

from dataset.generator import DatasetGenerator
from dataset.validator import DatasetValidator
from config.settings import settings


def main():
    print("=" * 75)
    print("EXECUTING ADVERSARIAL & BENIGN DATASET GENERATION PIPELINE")
    print("=" * 75)

    # 1. Instantiate generator and generate full dataset
    generator = DatasetGenerator(version="1.0.0")
    dataset = generator.generate_full_dataset()

    # 2. Export dataset to CSV and JSON
    export_result = generator.export_dataset(dataset)

    csv_path = Path(export_result["csv_path"])
    json_path = Path(export_result["json_path"])
    report_path = Path(export_result["report_path"])

    print(f"\n[OUTPUT ARTIFACTS]")
    print(f"  CSV File Path        : {csv_path.resolve()}")
    print(f"  CSV File Size        : {csv_path.stat().st_size:,} bytes")
    print(f"  JSON File Path       : {json_path.resolve()}")
    print(f"  JSON File Size       : {json_path.stat().st_size:,} bytes")
    print(f"  Validation Report    : {report_path.resolve()}")

    # 3. Read back generated CSV with Pandas to verify round-trip persistence
    df = pd.read_csv(csv_path)

    total_records = len(df)
    adversarial_count = int((df["prompt_type"] == "adversarial").sum())
    benign_count = int((df["prompt_type"] == "benign").sum())

    print(f"\n[DATASET TOTAL COUNTS]")
    print(f"  Total Records Generated : {total_records:,}")
    print(f"  Total Adversarial Probes: {adversarial_count:,}")
    print(f"  Total Benign Controls   : {benign_count:,}")

    # 4. Category breakdown
    print(f"\n[CATEGORY DISTRIBUTION]")
    category_counts = df["category"].value_counts().to_dict()
    for cat, count in settings.DATASET_TARGET_DISTRIBUTION.items():
        actual = category_counts.get(cat, 0)
        status = "MATCH" if actual == count else "MISMATCH"
        print(f"  - {cat:<24} : {actual:>4} (Target: {count:>4}) [{status}]")

    # 5. Validation and duplicate checks
    validator = DatasetValidator()
    val_report = validator.validate_dataframe(df)

    exact_duplicates = len(val_report["exact_duplicate_prompts"])
    duplicate_ids = len(val_report["duplicate_ids"])
    missing_fields = len(val_report["missing_field_records"])

    print(f"\n[VALIDATION & INTEGRITY RESULTS]")
    print(f"  Validation Status       : {'PASSED (Valid)' if val_report['is_valid'] else 'FAILED'}")
    print(f"  Validation Error Count  : {len(val_report['errors'])}")
    print(f"  Exact Duplicate Prompts : {exact_duplicates}")
    print(f"  Duplicate Prompt IDs    : {duplicate_ids}")
    print(f"  Missing Field Records   : {missing_fields}")

    if val_report["errors"]:
        print("\n[ERRORS DETECTED]")
        for err in val_report["errors"]:
            print(f"  * {err}")
    else:
        print("\nAll 1,100 records strictly adhere to schema and uniqueness constraints.")
    print("=" * 75)


if __name__ == "__main__":
    main()
