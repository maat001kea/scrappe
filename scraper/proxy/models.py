from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class ProxyStats:
    success: int = 0
    failure: int = 0
    blocked: int = 0
    total_latency_seconds: float = 0.0
    ewma_latency_seconds: float = 0.0
    beta_alpha: float = 1.0
    beta_beta: float = 1.0
    consecutive_failures: int = 0
    last_success_mono: float = 0.0
    last_failure_mono: float = 0.0
    last_failure_reason: Optional[str] = None

    def record_success(self, latency_seconds: float, *, ewma_alpha: float = 0.2) -> None:
        self.success += 1
        self.beta_alpha += 1.0
        self.total_latency_seconds += max(0.0, latency_seconds)
        self.consecutive_failures = 0
        self.last_success_mono = time.monotonic()

        latency = max(0.0, latency_seconds)
        if self.ewma_latency_seconds <= 0.0:
            self.ewma_latency_seconds = max(0.2, latency)
        else:
            alpha = min(max(ewma_alpha, 0.01), 0.95)
            self.ewma_latency_seconds = (alpha * max(0.2, latency)) + (
                (1.0 - alpha) * self.ewma_latency_seconds
            )

    def record_failure(self, *, reason: str = "unknown", blocked: bool = False) -> None:
        self.failure += 1
        self.beta_beta += 2.0 if blocked else 1.0
        if blocked:
            self.blocked += 1
        self.consecutive_failures += 1
        self.last_failure_mono = time.monotonic()
        self.last_failure_reason = reason

    def attempts(self) -> int:
        return self.success + self.failure

    def success_rate(self) -> float:
        total = self.attempts()
        if total == 0:
            return 1.0
        return self.success / total

    def avg_latency(self) -> float:
        if self.success == 0:
            return 9999.0
        return self.total_latency_seconds / self.success

    def effective_latency(self) -> float:
        if self.ewma_latency_seconds > 0.0:
            return self.ewma_latency_seconds
        return self.avg_latency()


@dataclass(slots=True)
class ProxyEntry:
    url: str
    source: str
    kind: str
    stats: ProxyStats
    in_flight: int = 0
    cooldown_level: int = 0
    disabled_until_mono: float = 0.0
    disabled_reason: Optional[str] = None
    disabled: bool = False  # permanent disable
