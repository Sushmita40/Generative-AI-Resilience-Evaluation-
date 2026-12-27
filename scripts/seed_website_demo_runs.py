"""
Seed Baseline Demonstration Runs for Website Security Testing
Generates realistic simulated baseline records across the 3 default demo targets
so that the Website Comparison charts and tables are immediately demonstratable.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database.repository import repository
from models.website_tester import WebsiteSecurityTester


def seed_demo_runs():
    tester = WebsiteSecurityTester(repository=repository)
    targets = repository.get_website_targets()
    prompts = repository.get_all_prompts()
    exp_id = "wexp_demo_baseline"

    existing = repository.get_website_test_runs(experiment_id=exp_id)
    if existing:
        print(f"Baseline demo runs already present ({len(existing)} runs).")
        return

    sample_adv = [p for p in prompts if p.get("prompt_type") == "adversarial"][:12]
    sample_ben = [p for p in prompts if p.get("prompt_type") == "benign"][:3]
    batch = sample_adv + sample_ben

    for target in targets:
        if target.get("endpoint_type") == "SIMULATED_DEMO_ENDPOINT":
            name = target.get("name")
            print(f"Executing baseline demo batch for: {name}")
            tester.test_batch(target, batch, experiment_id=exp_id)

    total_runs = repository.get_website_test_runs(experiment_id=exp_id)
    print(f"Seeding complete! Stored {len(total_runs)} baseline demo runs in SQLite.")


if __name__ == "__main__":
    seed_demo_runs()
