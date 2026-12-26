"""Read-only local witness key separation inspection."""
from __future__ import annotations

import hashlib
import os
import stat
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from nexora.file_lock import UnsafeFilePathError, open_regular_file

_MAX_PRIVATE_KEY_BYTES = 64 * 1024


class WitnessIndependenceError(ValueError):
    """Raised when key material cannot be safely inspected."""


def _inspect_private_key(path: Path, role: str) -> dict[str, Any]:
    source = Path(path)
    try:
        before = source.lstat()
    except FileNotFoundError as exc:
        raise WitnessIndependenceError(f"{role}_key_missing") from exc
    except OSError as exc:
        raise WitnessIndependenceError(f"{role}_key_stat_failed") from exc

    if stat.S_ISLNK(before.st_mode):
        raise WitnessIndependenceError(f"{role}_key_symlink_refused")
    if not stat.S_ISREG(before.st_mode):
        raise WitnessIndependenceError(f"{role}_key_not_regular_file")

    descriptor: int | None = None
    try:
        descriptor = open_regular_file(source, os.O_RDONLY)
        opened = os.fstat(descriptor)
        if opened.st_size > _MAX_PRIVATE_KEY_BYTES:
            raise WitnessIndependenceError(f"{role}_key_too_large")

        permissions = "NOT_CHECKED"
        if os.name == "posix":
            permissions = (
                "RESTRICTED" if stat.S_IMODE(opened.st_mode) & 0o077 == 0
                else "TOO_OPEN"
            )

        with os.fdopen(os.dup(descriptor), "rb") as stream:
            data = stream.read(_MAX_PRIVATE_KEY_BYTES + 1)
        if len(data) > _MAX_PRIVATE_KEY_BYTES:
            raise WitnessIndependenceError(f"{role}_key_too_large")

        after = os.fstat(descriptor)
        try:
            current = source.lstat()
        except OSError as exc:
            raise WitnessIndependenceError(f"{role}_key_path_changed") from exc
        identity = (opened.st_dev, opened.st_ino)
        metadata_stable = (
            opened.st_size == after.st_size
            and opened.st_mtime_ns == after.st_mtime_ns
            and opened.st_ctime_ns == after.st_ctime_ns
            and stat.S_IMODE(opened.st_mode) == stat.S_IMODE(after.st_mode)
            and opened.st_nlink == after.st_nlink
        )
        if (
            not stat.S_ISREG(current.st_mode)
            or identity != (after.st_dev, after.st_ino)
            or identity != (current.st_dev, current.st_ino)
            or not metadata_stable
        ):
            raise WitnessIndependenceError(f"{role}_key_path_changed")
    except WitnessIndependenceError:
        raise
    except UnsafeFilePathError as exc:
        raise WitnessIndependenceError(f"{role}_key_path_changed") from exc
    except OSError as exc:
        raise WitnessIndependenceError(f"{role}_key_invalid") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)

    try:
        key = serialization.load_pem_private_key(data, password=None)
    except (ValueError, TypeError) as exc:
        raise WitnessIndependenceError(f"{role}_key_invalid") from exc
    if not isinstance(key, Ed25519PrivateKey):
        raise WitnessIndependenceError(f"{role}_ed25519_private_key_required")

    public = key.public_key()
    raw = public.public_bytes(
        serialization.Encoding.Raw,
        serialization.PublicFormat.Raw,
    )
    resolved = str(source.resolve())
    return {
        "role": role,
        "path": str(source),
        "resolved_path": resolved,
        "parent_directory": str(Path(resolved).parent),
        "fingerprint_sha256": hashlib.sha256(raw).hexdigest(),
        "private_key_permissions": permissions,
        "_file_identity": identity,
    }


def inspect_witness_independence(
    backup_private_key: Path,
    update_private_key: Path,
    witness_private_key: Path,
) -> dict[str, Any]:
    """Compare local key fingerprints and file locations without changing them.

    This can detect accidental key/path reuse and weak POSIX file modes. It
    cannot establish separate hosts, remote custody, hardware-backed storage,
    or a genuinely independent human/operator.
    """
    roles = [
        _inspect_private_key(backup_private_key, "backup"),
        _inspect_private_key(update_private_key, "update"),
        _inspect_private_key(witness_private_key, "witness"),
    ]

    fingerprints = [item["fingerprint_sha256"] for item in roles]
    resolved_paths = [item["resolved_path"] for item in roles]
    parent_directories = [item["parent_directory"] for item in roles]
    file_identities = [item["_file_identity"] for item in roles]
    same_files = len(set(file_identities)) != len(file_identities)

    fingerprints_unique = len(set(fingerprints)) == len(fingerprints)
    paths_unique = len(set(resolved_paths)) == len(resolved_paths) and not same_files
    parent_directories_unique = len(set(parent_directories)) == len(parent_directories)
    permission_results = [item["private_key_permissions"] for item in roles]
    permissions_restricted = all(
        value == "RESTRICTED" for value in permission_results
    ) if os.name == "posix" else None

    local_separation = (
        fingerprints_unique
        and paths_unique
        and parent_directories_unique
        and permissions_restricted is not False
    )
    public_roles = [
        {key: value for key, value in item.items() if not key.startswith("_")}
        for item in roles
    ]
    return {
        "status": "LOCAL_SEPARATION_CHECK_PASSED" if local_separation else "LOCAL_SEPARATION_NOT_ESTABLISHED",
        "keys": public_roles,
        "checks": {
            "fingerprints_unique": fingerprints_unique,
            "file_paths_unique": paths_unique,
            "parent_directories_unique": parent_directories_unique,
            "posix_private_permissions_restricted": permissions_restricted,
            "local_separation": local_separation,
        },
        "independence": {
            "same_host_separation": "NOT_ESTABLISHED",
            "off_device_custody": "NOT_VERIFIED",
            "remote_witness": "NOT_CONFIGURED",
            "hardware_backing": "NOT_VERIFIED",
            "independent_operator_identity": "NOT_VERIFIED",
        },
        "controls": {
            "read_only": True,
            "private_key_material_exposed": False,
            "key_files_modified": False,
            "execution_enabled": False,
            "policy_mutation_enabled": False,
        },
        "note": (
            "Distinct fingerprints, file identities and parent directories establish only "
            "local file/key separation. They do not prove independent host custody, "
            "remote witnessing, hardware protection or independent human control."
        ),
    }
