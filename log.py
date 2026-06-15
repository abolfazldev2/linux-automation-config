import logging
from pathlib import Path

def setup_logging(enable_log: bool, phase: str):
    logging.getLogger().handlers.clear()

    handlers = [logging.StreamHandler()]
    if enable_log:
        Path("logs").mkdir(exist_ok=True)
        handlers.append(logging.FileHandler("logs/automation.log"))

    logging.basicConfig(
        level=logging.INFO,
        format=f"%(asctime)s | %(levelname)s | {phase} | %(message)s",
        handlers=handlers
    )
