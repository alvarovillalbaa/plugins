"""Fixture helpers for a project-owned test replica, with no database driver.

The adapter creates a fresh resource exclusively, records its Receipt durably
before returning, and handles partial creation failures. Its lookup must return
None only on confirmed absence. Removal must atomically match the receipt and
refuse active resources. Stop workers before leaving the fixture. On a hard
stop, use release() only after reconciling the recorded owner and liveness.
"""

from contextlib import contextmanager
from dataclasses import dataclass
from shutil import disk_usage
from uuid import uuid4


@dataclass(frozen=True)
class Receipt:
    run_id: str
    resource_id: str


def release(adapter, receipt):
    """Idempotent teardown by immutable ID and owner, never by display name."""
    if not receipt.run_id or not receipt.resource_id:
        raise ValueError("Missing ownership evidence")
    current = adapter.lookup(receipt.resource_id)
    if current is None:
        return
    if current != receipt:
        raise RuntimeError(f"Ownership mismatch for {receipt.resource_id}")
    adapter.remove_if_owned_and_idle(receipt)
    if adapter.lookup(receipt.resource_id) is not None:
        raise RuntimeError(f"Storage remains for {receipt.resource_id}")


@contextmanager
def disposable_storage(adapter, filesystem, *, peak_bytes, reserve_bytes, cap_bytes, report):
    """Check a budget on the actual volume and report measurements on exit.

    The caller must enforce limits during the run. The report is a mutable
    mapping so measurements remain available on exceptions and cancellation.
    """
    if any(type(n) is not int or n <= 0 for n in (peak_bytes, reserve_bytes, cap_bytes)):
        raise ValueError("A positive peak, reserve and cap in bytes are required")
    free = disk_usage(filesystem).free
    report.update(free_before=free, peak_bytes=peak_bytes, cleanup="not allocated")
    if peak_bytes > cap_bytes or free - peak_bytes < reserve_bytes:
        raise RuntimeError("Storage budget exceeded")
    try:
        with _owned_resource(adapter, report) as receipt:
            yield receipt
    finally:
        report["free_after"] = disk_usage(filesystem).free


@contextmanager
def _owned_resource(adapter, report):
    """Shared lifecycle after disk preflight, or for a memory-only test double."""
    run_id = uuid4().hex
    report.update(run_id=run_id, cleanup="unverified")
    receipt = adapter.create_exclusive(run_id)
    if not isinstance(receipt, Receipt) or receipt.run_id != run_id or not receipt.resource_id:
        raise RuntimeError("Unverified creation receipt")
    report["resource_id"] = receipt.resource_id
    if adapter.lookup(receipt.resource_id) != receipt:
        raise RuntimeError("Unverified test storage identity")
    try:
        yield receipt
    finally:
        release(adapter, receipt)
        report["cleanup"] = "verified absent"
