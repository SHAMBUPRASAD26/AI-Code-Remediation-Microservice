import logging
import time
import csv
from pathlib import Path
from typing import Optional

# Basic console logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("ai-codefix")


LOG_CSV_PATH = Path("logs.csv")


def log_metrics(
    language: str,
    cwe: str,
    model_used: str,
    input_tokens: int,
    output_tokens: int,
    latency_ms: int
) -> None:
    logger.info(
        "language=%s cwe=%s model=%s input_tokens=%d output_tokens=%d latency_ms=%d",
        language, cwe, model_used, input_tokens, output_tokens, latency_ms
    )

    # Append to CSV
    new_file = not LOG_CSV_PATH.exists()
    with LOG_CSV_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow([
                "timestamp",
                "language",
                "cwe",
                "model_used",
                "input_tokens",
                "output_tokens",
                "latency_ms",
            ])
        writer.writerow([
            int(time.time()),
            language,
            cwe,
            model_used,
            input_tokens,
            output_tokens,
            latency_ms,
        ])
