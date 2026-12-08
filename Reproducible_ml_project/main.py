import json
import subprocess
import sys

METRICS_PATH = "reports/metrics.json"


def main():
    result = subprocess.run(["dvc", "repro"])
    if result.returncode != 0:
        sys.exit("dvc repro failed, see the messages above")

    with open(METRICS_PATH) as f:
        metrics = json.load(f)

    print("\nTest set results:")
    for name, value in metrics.items():
        print(f"  {name}: {value:,.4f}" if name == "r2" else f"  {name}: {value:,.0f}")


if __name__ == "__main__":
    main()
