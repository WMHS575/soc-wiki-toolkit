from __future__ import annotations

import argparse
import json
import re
import struct
import zlib
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import lz4.block


NPK_HEADER = struct.Struct("<4sIIIII")
NPK_ENTRY = struct.Struct("<7I")
PRINTABLE_RE = re.compile(rb"[\x20-\x7e]{4,}")
MAX_SAMPLE_STRINGS = 12
MAX_SAMPLE_BYTES = 262_144


@dataclass
class Header:
    entry_count: int
    unknown_1: int
    entry_encryption_mode: int
    hash_mode: int
    entry_offset: int


@dataclass
class Entry:
    index: int
    id_value: int
    offset: int
    packed_size: int
    raw_size: int
    checksum_packed: int
    checksum_raw: int
    flags: int

    @property
    def compression_mode(self) -> int:
        return self.flags & 0xFF

    @property
    def encryption_mode(self) -> int:
        return (self.flags >> 16) & 0xFF

    @property
    def id_hex(self) -> str:
        return f"{self.id_value:08x}"


def sizeof_fmt(size: int | float | None) -> str:
    if size is None:
        return ""
    value = float(size)
    for unit in ["B", "KiB", "MiB", "GiB", "TiB"]:
        if abs(value) < 1024.0 or unit == "TiB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024.0
    return str(size)


def relpath(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def read_header(handle) -> Header:
    handle.seek(0)
    payload = handle.read(NPK_HEADER.size)
    if len(payload) != NPK_HEADER.size:
        raise ValueError("File is too small for an NXPK header")
    magic, entry_count, unknown_1, entry_encryption_mode, hash_mode, entry_offset = NPK_HEADER.unpack(payload)
    if magic != b"NXPK":
        raise ValueError(f"Not an NXPK package: magic={magic!r}")
    return Header(entry_count, unknown_1, entry_encryption_mode, hash_mode, entry_offset)


def read_entries(handle, header: Header) -> list[Entry]:
    handle.seek(header.entry_offset)
    table = handle.read(header.entry_count * NPK_ENTRY.size)
    if len(table) != header.entry_count * NPK_ENTRY.size:
        raise ValueError("NXPK entry table is truncated")
    entries: list[Entry] = []
    for index in range(header.entry_count):
        start = index * NPK_ENTRY.size
        id_value, offset, packed_size, raw_size, checksum_packed, checksum_raw, flags = NPK_ENTRY.unpack_from(table, start)
        entries.append(
            Entry(
                index=index,
                id_value=id_value,
                offset=offset,
                packed_size=packed_size,
                raw_size=raw_size,
                checksum_packed=checksum_packed,
                checksum_raw=checksum_raw,
                flags=flags,
            )
        )
    return entries


def decrypt_mode_1(payload: bytes) -> bytes:
    """NXPK NeoX simple crypt: XOR the first 128 bytes with an incrementing key."""
    output = bytearray(payload)
    key = 6
    for pos in range(min(128, len(output))):
        output[pos] ^= key
        key = (key + 1) & 0xFF
    return bytes(output)


def decrypt_mode_4(payload: bytes, entry: Entry) -> bytes:
    """SimpleCryptEx variant used by other NeoX titles; retained for mixed packages."""
    output = bytearray(payload)
    if entry.packed_size < 0x81:
        offset = 0
        length = entry.packed_size
    else:
        offset = (entry.raw_size >> 1) % (entry.packed_size - 0x80)
        length = (((entry.checksum_raw << 1) & 0xFFFFFFFF) % 0x60) + 0x20
    key = (entry.raw_size ^ entry.checksum_raw) & 0xFF
    stop = min(offset + length, len(output))
    for pos in range(offset, stop):
        output[pos] ^= key
        key = (key + 1) & 0xFF
    return bytes(output)


def unpack_entry(payload: bytes, entry: Entry) -> bytes:
    if entry.encryption_mode == 1:
        payload = decrypt_mode_1(payload)
    elif entry.encryption_mode == 4:
        payload = decrypt_mode_4(payload, entry)
    elif entry.encryption_mode != 0:
        raise ValueError(f"Unsupported encryption mode {entry.encryption_mode}")

    if entry.compression_mode == 0:
        return payload
    if entry.compression_mode == 1:
        return zlib.decompress(payload)
    if entry.compression_mode == 2:
        return lz4.block.decompress(payload, uncompressed_size=entry.raw_size)
    raise ValueError(f"Unsupported compression mode {entry.compression_mode}")


def sniff_type(payload: bytes) -> str:
    probe = payload[:4096]
    stripped = probe.lstrip(b"\x00\r\n\t ")
    if payload.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if payload.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if payload.startswith(b"DDS "):
        return "dds"
    if payload.startswith(b"KTX "):
        return "ktx"
    if b"ftyp" in payload[:16]:
        return "mp4"
    if stripped.startswith(b"<?xml") or stripped.startswith(b"<"):
        return "xml"
    if stripped.startswith((b"{", b"[")):
        return "json_or_text"
    if payload.startswith(b"RAWANIMA"):
        return "rawanima"
    if payload.startswith(b"\xc1YA") or payload.startswith(b"\xc0YA") or b"NeoX" in probe:
        return "neox_binary_object"
    printable = sum(1 for byte in probe if byte in b"\r\n\t" or 32 <= byte <= 126)
    if probe and printable / len(probe) > 0.85:
        return "text"
    if PRINTABLE_RE.search(probe):
        return "binary_with_strings"
    return "binary"


def sample_strings(payload: bytes) -> list[str]:
    probe = payload[:MAX_SAMPLE_BYTES]
    seen: set[str] = set()
    samples: list[str] = []
    for match in PRINTABLE_RE.finditer(probe):
        value = match.group(0).decode("utf-8", errors="ignore").strip()
        if not value or value in seen:
            continue
        if len(value) > 96:
            value = value[:93] + "..."
        seen.add(value)
        samples.append(value)
        if len(samples) >= MAX_SAMPLE_STRINGS:
            break
    return samples


def entry_to_json(entry: Entry, unpacked: bytes | None, error: str | None) -> dict[str, Any]:
    item: dict[str, Any] = {
        "index": entry.index,
        "id_hex": entry.id_hex,
        "offset": entry.offset,
        "packed_size": entry.packed_size,
        "packed_size_label": sizeof_fmt(entry.packed_size),
        "raw_size": entry.raw_size,
        "raw_size_label": sizeof_fmt(entry.raw_size),
        "flags_hex": f"0x{entry.flags:08x}",
        "compression_mode": entry.compression_mode,
        "encryption_mode": entry.encryption_mode,
        "checksum_packed_hex": f"0x{entry.checksum_packed:08x}",
        "checksum_raw_hex": f"0x{entry.checksum_raw:08x}",
    }
    if unpacked is not None:
        item["sniff_type"] = sniff_type(unpacked)
        item["sample_strings"] = sample_strings(unpacked)
        item["unpack_ok"] = True
    else:
        item["sniff_type"] = "unreadable"
        item["sample_strings"] = []
        item["unpack_ok"] = False
        item["unpack_error"] = error
    return item


def inspect_package(path: Path, install_root: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        header = read_header(handle)
        entries = read_entries(handle, header)
        entry_items: list[dict[str, Any]] = []
        compression_counts: Counter[int] = Counter()
        encryption_counts: Counter[int] = Counter()
        type_counts: Counter[str] = Counter()
        error_counts: Counter[str] = Counter()
        ok_count = 0
        for entry in entries:
            compression_counts[entry.compression_mode] += 1
            encryption_counts[entry.encryption_mode] += 1
            error = None
            unpacked = None
            try:
                handle.seek(entry.offset)
                packed = handle.read(entry.packed_size)
                if len(packed) != entry.packed_size:
                    raise ValueError("Packed payload is truncated")
                unpacked = unpack_entry(packed, entry)
                ok_count += 1
            except Exception as exc:  # noqa: BLE001 - cataloging failures is useful here.
                error = f"{type(exc).__name__}: {exc}"
                error_counts[error] += 1
            item = entry_to_json(entry, unpacked, error)
            type_counts[item["sniff_type"]] += 1
            entry_items.append(item)

    interesting = [
        item
        for item in entry_items
        if item.get("sample_strings") or item.get("sniff_type") in {"xml", "text", "json_or_text", "neox_binary_object", "rawanima"}
    ][:300]

    return {
        "package": relpath(path, install_root),
        "size": path.stat().st_size,
        "size_label": sizeof_fmt(path.stat().st_size),
        "header": {
            "entry_count": header.entry_count,
            "unknown_1": header.unknown_1,
            "entry_encryption_mode": header.entry_encryption_mode,
            "hash_mode": header.hash_mode,
            "entry_offset": header.entry_offset,
            "entry_table_size": header.entry_count * NPK_ENTRY.size,
        },
        "unpack_ok_count": ok_count,
        "unpack_error_count": len(entries) - ok_count,
        "compression_counts": sorted(compression_counts.items()),
        "encryption_counts": sorted(encryption_counts.items()),
        "sniff_type_counts": type_counts.most_common(),
        "error_counts": error_counts.most_common(20),
        "interesting_entries": interesting,
        "entries": entry_items,
    }


def write_package_markdown(package: dict[str, Any], output_path: Path) -> None:
    lines: list[str] = [
        f"# {package['package']} NPK Catalog",
        "",
        f"- Size: {package['size_label']}",
        f"- Entries: {package['header']['entry_count']}",
        f"- Unpack OK: {package['unpack_ok_count']} / {package['header']['entry_count']}",
        f"- Entry offset: `{package['header']['entry_offset']}`",
        "",
        "## Type Counts",
        "",
        "| Type | Count |",
        "| --- | ---: |",
    ]
    for label, count in package.get("sniff_type_counts", []):
        lines.append(f"| {label} | {count} |")
    lines.extend(["", "## Interesting Entries", "", "| Index | ID | Type | Raw Size | Sample strings |", "| ---: | --- | --- | ---: | --- |"])
    for item in package.get("interesting_entries", [])[:120]:
        samples = "<br>".join(f"`{value}`" for value in item.get("sample_strings", [])[:6])
        lines.append(
            f"| {item['index']} | `{item['id_hex']}` | {item['sniff_type']} | {item['raw_size_label']} | {samples} |"
        )
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def package_slug(path: Path) -> str:
    value = path.as_posix().lower()
    value = value.replace("/", "__").replace("\\", "__")
    return re.sub(r"[^a-z0-9_.-]+", "_", value)


def inspect_packages(install_root: Path, package_paths: list[str], output_root: Path) -> dict[str, Any]:
    output_root.mkdir(parents=True, exist_ok=True)
    packages: list[dict[str, Any]] = []
    for package_name in package_paths:
        path = install_root / package_name
        if not path.exists():
            packages.append({"package": package_name.replace("\\", "/"), "missing": True})
            continue
        package = inspect_package(path, install_root)
        packages.append(package)
        slug = package_slug(Path(package["package"]))
        (output_root / f"{slug}.json").write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
        write_package_markdown(package, output_root / f"{slug}.md")

    summary = {
        "generated_at": datetime.now().isoformat(),
        "install_root": str(install_root),
        "packages": [
            {
                "package": package.get("package"),
                "missing": package.get("missing", False),
                "size_label": package.get("size_label"),
                "entry_count": package.get("header", {}).get("entry_count"),
                "unpack_ok_count": package.get("unpack_ok_count"),
                "unpack_error_count": package.get("unpack_error_count"),
                "compression_counts": package.get("compression_counts"),
                "encryption_counts": package.get("encryption_counts"),
                "sniff_type_counts": package.get("sniff_type_counts"),
                "interesting_entry_count": len(package.get("interesting_entries", [])),
            }
            for package in packages
        ],
    }
    (output_root / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    write_summary_markdown(summary, output_root / "summary.md")
    return summary


def write_summary_markdown(summary: dict[str, Any], output_path: Path) -> None:
    lines: list[str] = [
        "# NXPK NPK Unpack Summary",
        "",
        f"- Generated at: `{summary.get('generated_at')}`",
        f"- Install root: `{summary.get('install_root')}`",
        "",
        "| Package | Entries | OK | Errors | Main types |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for package in summary.get("packages", []):
        if package.get("missing"):
            lines.append(f"| `{package.get('package')}` |  |  |  | missing |")
            continue
        type_text = ", ".join(f"{label}: {count}" for label, count in package.get("sniff_type_counts", [])[:5])
        lines.append(
            f"| `{package.get('package')}` | {package.get('entry_count')} | {package.get('unpack_ok_count')} | "
            f"{package.get('unpack_error_count')} | {type_text} |"
        )
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

