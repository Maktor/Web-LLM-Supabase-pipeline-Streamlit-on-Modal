from collector_web import run_collector
from structurer import run_structurer
from loader import run_loader

if __name__ == "__main__":
    run_collector()
    run_structurer()
    run_loader()
    print("[main] Pipeline complete.")
