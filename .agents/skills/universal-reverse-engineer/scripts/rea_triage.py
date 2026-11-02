#!/usr/bin/env python3
"""
Universal Binary Triage & Format Identifier (rea_triage.py)
Part of universal-reverse-engineer skill.
Zero-dependency, pure Python 3 standard library.
"""

import sys
import os
import struct
import hashlib
import json
import math
from pathlib import Path

def compute_hashes_and_entropy(file_path, block_size=65536):
    md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()
    byte_counts = [0] * 256
    total_bytes = 0

    with open(file_path, 'rb') as f:
        while True:
            chunk = f.read(block_size)
            if not chunk:
                break
            total_bytes += len(chunk)
            md5.update(chunk)
            sha1.update(chunk)
            sha256.update(chunk)
            for b in chunk:
                byte_counts[b] += 1

    entropy = 0.0
    if total_bytes > 0:
        for count in byte_counts:
            if count > 0:
                p = count / total_bytes
                entropy -= p * math.log2(p)

    return {
        "size_bytes": total_bytes,
        "md5": md5.hexdigest(),
        "sha1": sha1.hexdigest(),
        "sha256": sha256.hexdigest(),
        "shannon_entropy": round(entropy, 4)
    }

def detect_format(file_path):
    with open(file_path, 'rb') as f:
        header = f.read(4096)
    
    if len(header) < 4:
        return {"category": "unknown", "format": "empty_or_too_small"}

    # 1. ELF
    if header.startswith(b'\x7fELF'):
        ei_class = header[4] if len(header) > 4 else 0
        ei_data = header[5] if len(header) > 5 else 0
        is_64 = ei_class == 2
        is_le = ei_data == 1
        endian = '<' if is_le else '>'
        e_type = "unknown"
        e_machine = "unknown"
        if len(header) >= 20:
            e_type_val, e_machine_val = struct.unpack_from(endian + 'HH', header, 16)
            types = {1: "REL (Relocatable)", 2: "EXEC (Executable)", 3: "DYN (Shared object / PIE)", 4: "CORE"}
            e_type = types.get(e_type_val, f"Type_{e_type_val}")
            machines = {
                0x03: "x86", 0x3E: "x86_64", 0x28: "ARM", 0xB7: "AArch64",
                0x08: "MIPS", 0x14: "PowerPC", 0x15: "PowerPC64", 0xF3: "RISC-V"
            }
            e_machine = machines.get(e_machine_val, f"Arch_{hex(e_machine_val)}")
        return {
            "category": "native_binary",
            "format": "ELF",
            "bits": 64 if is_64 else 32,
            "endian": "little" if is_le else "big",
            "elf_type": e_type,
            "machine": e_machine
        }

    # 2. Windows PE / DOS
    if header.startswith(b'MZ'):
        if len(header) >= 64:
            e_lfanew = struct.unpack_from('<I', header, 60)[0]
            with open(file_path, 'rb') as f:
                f.seek(e_lfanew)
                pe_sig = f.read(4)
                if pe_sig == b'PE\x00\x00':
                    coff_header = f.read(20)
                    if len(coff_header) == 20:
                        machine_val, num_sections = struct.unpack_from('<HH', coff_header, 0)
                        pe_machines = {0x014c: "i386", 0x8664: "AMD64 (x64)", 0x01c0: "ARM", 0xaa64: "ARM64"}
                        machine = pe_machines.get(machine_val, f"Machine_{hex(machine_val)}")
                        opt_magic_bytes = f.read(2)
                        opt_magic = struct.unpack_from('<H', opt_magic_bytes, 0)[0] if len(opt_magic_bytes) == 2 else 0
                        is_pe32_plus = opt_magic == 0x20b
                        return {
                            "category": "native_binary",
                            "format": "PE",
                            "subformat": "PE32+" if is_pe32_plus else "PE32",
                            "machine": machine,
                            "sections_count": num_sections
                        }
        return {"category": "native_binary", "format": "DOS MZ Executable"}

    # 3. Mach-O
    macho_magics = {
        b'\xfe\xed\xfa\xce': ("Mach-O 32-bit", "big"),
        b'\xce\xfa\xed\xfe': ("Mach-O 32-bit", "little"),
        b'\xfe\xed\xfa\xcf': ("Mach-O 64-bit", "big"),
        b'\xcf\xfa\xed\xfe': ("Mach-O 64-bit", "little"),
        b'\xca\xfe\xba\xbe': ("Mach-O Universal / Fat", "big"),
        b'\xbe\xba\xfe\xca': ("Mach-O Universal / Fat", "little"),
    }
    for magic, (desc, end) in macho_magics.items():
        if header.startswith(magic):
            return {"category": "native_binary", "format": desc, "endian": end}

    # 4. WebAssembly (WASM)
    if header.startswith(b'\x00asm'):
        version = struct.unpack_from('<I', header, 4)[0] if len(header) >= 8 else 1
        return {"category": "bytecode", "format": "WASM", "version": version}

    # 5. Java / JVM / DEX
    if header.startswith(b'dex\n'):
        dex_version = header[4:7].decode('ascii', errors='ignore')
        return {"category": "mobile_android", "format": "Android DEX", "version": dex_version}

    # 6. SQLite
    if header.startswith(b'SQLite format 3\x00'):
        return {"category": "database", "format": "SQLite 3"}

    # 7. ZIP-based (APK, JAR, IPA, docx, etc.)
    if header.startswith(b'PK\x03\x04') or header.startswith(b'PK\x05\x06'):
        # Check if APK or standard zip
        is_apk = False
        with open(file_path, 'rb') as f:
            content_preview = f.read(65536)
            if b'AndroidManifest.xml' in content_preview or b'classes.dex' in content_preview:
                is_apk = True
        return {
            "category": "archive_package",
            "format": "Android APK" if is_apk else "ZIP Archive",
            "is_apk": is_apk
        }

    # 8. Electron ASAR
    if len(header) >= 16:
        # ASAR header is Chromium Pickle: size(4), pickle_header(12)...
        pickle_magic = header[0:4]
        try:
            p_size = struct.unpack('<I', pickle_magic)[0]
            if p_size == 4 and header[12:16] != b'\x00\x00\x00\x00':
                # Check for json in the first 256 bytes
                if b'{"files":' in header[:512]:
                    return {"category": "javascript_electron", "format": "Electron ASAR Archive"}
        except Exception:
            pass

    # 9. GGUF AI Model
    if header.startswith(b'GGUF'):
        gguf_version = struct.unpack_from('<I', header, 4)[0] if len(header) >= 8 else 0
        return {"category": "ai_model", "format": "GGUF", "version": gguf_version}

    # 10. PCAP / PCAPNG
    if header.startswith(b'\xd4\xc3\xb2\xa1') or header.startswith(b'\xa1\xb2\xc3\xd4'):
        return {"category": "network_capture", "format": "PCAP"}
    if header.startswith(b'\x0a\x0d\x0d\x0a'):
        return {"category": "network_capture", "format": "PCAPNG"}

    # 11. Godot PCK
    if header.startswith(b'GDPC'):
        ver = struct.unpack_from('<I', header, 4)[0] if len(header) >= 8 else 0
        return {"category": "game_engine", "format": "Godot PCK", "version": ver}

    # 12. EVM Bytecode (hex text or binary)
    if header.startswith(b'60') or header.startswith(b'0x60'):
        return {"category": "blockchain_evm", "format": "EVM Bytecode Candidate (Hex)"}

    return {"category": "generic_or_unknown", "format": "Binary / Data", "header_hex": header[:16].hex()}

def run_triage(file_path):
    p = Path(file_path)
    if not p.is_file():
        return {"error": f"Path is not a regular file: {file_path}"}

    hashes = compute_hashes_and_entropy(p)
    fmt = detect_format(p)

    assessment = {
        "file_name": p.name,
        "path": str(p.resolve()),
        "integrity": hashes,
        "classification": fmt,
        "entropy_verdict": (
            "High Entropy (>7.5): Packed, compressed, or encrypted payload."
            if hashes["shannon_entropy"] > 7.5 else
            "Moderate Entropy (5.0-7.5): Standard compiled code or mixed data."
            if hashes["shannon_entropy"] >= 5.0 else
            "Low Entropy (<5.0): Sparse data, uncompressed text, or large padding."
        ),
        "recommended_next_step": get_recommendation(fmt)
    }
    return assessment

def get_recommendation(fmt):
    cat = fmt.get("category", "")
    f = fmt.get("format", "")
    if cat == "native_binary":
        return "Route to Native Workflow: inspect disassembly/pseudocode via Ghidra, Hopper, or IDA, or use string_harvester.py."
    elif cat == "javascript_electron":
        return "Route to Electron Workflow: unpack with asar_extractor.py, analyze main/renderer IPC and Source Maps."
    elif cat == "mobile_android":
        return "Route to Android Workflow: decompile with headless JADX or Apktool, analyze AndroidManifest.xml."
    elif cat == "bytecode" and f == "WASM":
        return "Route to WebAssembly Workflow: run wasm2wat or inspect exported functions and memory segments."
    elif cat == "ai_model":
        return "Route to AI Model Workflow: parse GGUF metadata, tensor architecture, and parameter quantization."
    elif cat == "network_capture":
        return "Route to Network Workflow: inspect frames with tshark, capinfos, or parse HTTP/DNS streams."
    elif cat == "archive_package":
        return "Route to Package Workflow: inspect member directory, extract entrypoints, verify manifests."
    return "Route to Generic Triage: examine strings, entropy blocks, and byte patterns."

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("Usage: python rea_triage.py <target_file> [--json]")
        print("Universal format detection, Shannon entropy, hashes and triage routing.")
        sys.exit(0)

    target = sys.argv[1]
    res = run_triage(target)
    if "--json" in sys.argv:
        print(json.dumps(res, indent=2))
    else:
        print(f"\n=== Universal Triage Report: {res.get('file_name', target)} ===")
        print(f"Path: {res.get('path')}")
        print(f"Size: {res.get('integrity', {}).get('size_bytes')} bytes")
        print(f"SHA-256: {res.get('integrity', {}).get('sha256')}")
        print(f"Entropy: {res.get('integrity', {}).get('shannon_entropy')} - {res.get('entropy_verdict')}")
        print(f"Format: {res.get('classification', {}).get('format')} [{res.get('classification', {}).get('category')}]")
        print(f"Next Step: {res.get('recommended_next_step')}\n")
