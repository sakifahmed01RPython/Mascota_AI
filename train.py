"""
Single entry point to run the full training pipeline.
Usage: python train.py
"""
import json
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent


def main():
    start = time.time()
    print("=" * 60)
    print("  Pet Food AI Formulator — Training Pipeline")
    print("=" * 60)

    # Phase 1: Data pipeline
    print("\n[1/3] Running data pipeline...")
    from training.data_pipeline import run as run_pipeline
    run_pipeline()

    # Phase 2: Train quality classifier
    print("\n[2/3] Training quality grade classifier...")
    from training.train_quality import run as run_quality
    quality_f1 = run_quality()

    # Phase 3: Train palatability regressor
    print("\n[3/3] Training palatability regressor...")
    from training.train_palatability import run as run_palatability
    pal_rmse, pal_r2 = run_palatability()

    elapsed = round(time.time() - start, 1)

    report = {
        "trained_at": datetime.now().isoformat(),
        "elapsed_seconds": elapsed,
        "quality_f1": round(quality_f1, 4),
        "palatability_rmse": round(pal_rmse, 4),
        "palatability_r2": round(pal_r2, 4),
    }

    report_path = ROOT / "models" / "training_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2))

    print("\n" + "=" * 60)
    print("  Training Complete!")
    print(f"  Quality Grade F1:     {quality_f1:.4f}")
    print(f"  Palatability RMSE:    {pal_rmse:.4f}")
    print(f"  Palatability R²:      {pal_r2:.4f}")
    print(f"  Total time:           {elapsed}s")
    print(f"  Report saved to:      models/training_report.json")
    print("=" * 60)


if __name__ == "__main__":
    main()
