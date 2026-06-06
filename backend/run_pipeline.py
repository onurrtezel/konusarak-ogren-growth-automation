# -*- coding: utf-8 -*-
"""
Konuşarak Öğren - Pipeline Orchestrator
Runs the full lead generation → enrichment → outreach pipeline.
"""

import time
import os
import sys
import json
import subprocess


def run_step(step_name, script_path):
    """Run a pipeline step and return timing info."""
    print(f"\n{'='*60}")
    print(f"🔄 Step: {step_name}")
    print(f"{'='*60}")

    start = time.time()

    # Use sys.executable to ensure we run with the same python environment
    result = subprocess.run(
        [sys.executable, script_path],
        capture_output=False,
        text=True,
        cwd=os.path.dirname(script_path),
    )

    elapsed = time.time() - start

    if result.returncode != 0:
        print(f"❌ {step_name} FAILED (exit code {result.returncode})")
        sys.exit(1)

    print(f"⏱️  {step_name} completed in {elapsed:.2f}s")
    return elapsed


def main():
    """Run the full pipeline."""
    print("🚀 Konuşarak Öğren — Growth Automation Pipeline")
    print("=" * 60)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    data_dir = os.path.join(project_root, "data")

    total_start = time.time()
    timings = {}

    # Step 1: Generate Leads
    timings["Generate Leads"] = run_step(
        "Generate Leads",
        os.path.join(script_dir, "generate_leads.py"),
    )

    # Step 2: Enrich Leads
    timings["Enrich Leads"] = run_step(
        "Enrich Leads",
        os.path.join(script_dir, "enrich_leads.py"),
    )

    # Step 3: Generate Outreach
    timings["Generate Outreach"] = run_step(
        "Generate Outreach",
        os.path.join(script_dir, "generate_outreach.py"),
    )

    total_elapsed = time.time() - total_start

    # ──────────────────────────────────────────
    # SUMMARY
    # ──────────────────────────────────────────
    print(f"\n{'='*60}")
    print("🏁 Pipeline Completed Successfully!")
    print(f"{'='*60}")
    print(f"Total Execution Time: {total_elapsed:.2f}s")
    print("Timings:")
    for step, duration in timings.items():
        print(f"  - {step}: {duration:.2f}s")

    # Load and print data summary
    final_file = os.path.join(data_dir, "leads_final.json")
    if os.path.exists(final_file):
        with open(final_file, "r", encoding="utf-8") as f:
            leads = json.load(f)

        print("\n📊 Pipeline Output Statistics:")
        print(f"  - Total Leads: {len(leads)}")
        
        stages = {}
        high_priority = 0
        avg_score = 0
        
        for l in leads:
            st = l.get("pipeline_stage", "new")
            stages[st] = stages.get(st, 0) + 1
            if l.get("lead_score", 0) >= 70:
                high_priority += 1
            avg_score += l.get("lead_score", 0)
            
        avg_score = avg_score / len(leads) if leads else 0
        
        print(f"  - Average Lead Score: {avg_score:.1f}")
        print(f"  - High Priority Leads (Score >= 70): {high_priority}")
        print("  - Stage Distribution:")
        for stage, count in stages.items():
            print(f"    * {stage}: {count}")
            
    print(f"\n✅ All outputs generated.")


if __name__ == "__main__":
    main()
