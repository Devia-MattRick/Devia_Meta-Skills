#!/usr/bin/env python3
"""
Comprehensive Unit Test Suite for universal-reverse-engineer scripts.
Verifies triage, entropy, string extraction, ASAR unpacking, and inventory cartography.
"""

import unittest
import os
import sys
import struct
import json
import tempfile
import shutil
from pathlib import Path

# Add scripts directory to path
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import rea_triage
import entropy_analyzer
import string_harvester
import asar_extractor
import inventory_repo

class TestUniversalSkill(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="rea_test_")

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_01_rea_triage_formats(self):
        # 1. Mock ELF binary
        elf_path = Path(self.test_dir) / "sample.elf"
        with open(elf_path, "wb") as f:
            # \x7fELF + 64bit(2) + little_endian(1) + version(1) + padding...
            f.write(b"\x7fELF\x02\x01\x01\x00" + b"\x00" * 8 + struct.pack("<HH", 2, 0x3E) + b"\x00" * 40)
        res = rea_triage.detect_format(elf_path)
        self.assertEqual(res["category"], "native_binary")
        self.assertEqual(res["format"], "ELF")
        self.assertEqual(res["machine"], "x86_64")

        # 2. Mock WASM module
        wasm_path = Path(self.test_dir) / "sample.wasm"
        with open(wasm_path, "wb") as f:
            f.write(b"\x00asm\x01\x00\x00\x00")
        res_wasm = rea_triage.detect_format(wasm_path)
        self.assertEqual(res_wasm["category"], "bytecode")
        self.assertEqual(res_wasm["format"], "WASM")
        self.assertEqual(res_wasm["version"], 1)

        # 3. Mock SQLite DB
        sqlite_path = Path(self.test_dir) / "sample.db"
        with open(sqlite_path, "wb") as f:
            f.write(b"SQLite format 3\x00" + b"\x00" * 84)
        res_sql = rea_triage.detect_format(sqlite_path)
        self.assertEqual(res_sql["category"], "database")
        self.assertEqual(res_sql["format"], "SQLite 3")

    def test_02_entropy_analyzer(self):
        # Low entropy: all zeros
        low_path = Path(self.test_dir) / "low.bin"
        with open(low_path, "wb") as f:
            f.write(b"\x00" * 4096)
        low_res = entropy_analyzer.analyze_entropy(low_path, block_size=2048)
        self.assertEqual(low_res["avg_entropy"], 0.0)
        self.assertFalse(low_res["is_likely_packed_or_encrypted"])

        # High entropy: pseudo-random / diverse bytes
        high_path = Path(self.test_dir) / "high.bin"
        with open(high_path, "wb") as f:
            # Cycle through all 256 bytes 16 times -> maximum entropy ~ 8.0
            f.write(bytes(range(256)) * 16)
        high_res = entropy_analyzer.analyze_entropy(high_path, block_size=2048)
        self.assertGreaterEqual(high_res["avg_entropy"], 7.9)
        self.assertTrue(high_res["is_likely_packed_or_encrypted"])

    def test_03_string_harvester(self):
        target_path = Path(self.test_dir) / "strings.bin"
        with open(target_path, "wb") as f:
            f.write(b"Garbage bytes \x00\x01\x02")
            f.write(b"https://api.github.com/v1/repos\x00")
            f.write(b"192.168.1.105\x00")
            f.write(b"/api/v2/authenticate\x00")
            # Write a UTF-16LE string
            f.write("SecretAdminToken".encode("utf-16le"))
            f.write(b"\x00\x00")

        res = string_harvester.harvest_strings(target_path, min_len=4)
        classes = res["classifications"]
        self.assertTrue(any("https://api.github.com/v1/repos" in x["value"] for x in classes["url"]))
        self.assertTrue(any("192.168.1.105" in x["value"] for x in classes["ipv4"]))
        self.assertTrue(any("/api/v2/authenticate" in x["value"] for x in classes["api_endpoint"]))
        self.assertTrue(any("SecretAdminToken" in x["value"] for x in classes["interesting_candidates"]))

    def test_04_asar_extractor(self):
        # Construct a synthetic valid ASAR archive
        # File 1: "hello.txt" -> "Hello World!" (size 12, offset 0)
        # File 2: "dir/sub.txt" -> "Nested content" (size 14, offset 12)
        payload1 = b"Hello World!"
        payload2 = b"Nested content"
        file_tree = {
            "files": {
                "hello.txt": {"size": len(payload1), "offset": "0"},
                "dir": {
                    "files": {
                        "sub.txt": {"size": len(payload2), "offset": str(len(payload1))}
                    }
                }
            }
        }
        json_bytes = json.dumps(file_tree).encode("utf-8")
        json_len = len(json_bytes)
        # ASAR header:
        # pickle magic = 4
        # header_bytes = 4 (for payload_size) + 4 (for pickle_size) + 4 (for json_len) + json_len
        # Aligned to 4 bytes
        pad = (4 - (json_len % 4)) % 4
        padded_json = json_bytes + (b"\x00" * pad)
        
        payload_bytes = len(padded_json) + 8 # pickle payload
        header_bytes = payload_bytes + 4
        
        prefix = struct.pack("<IIII", 4, header_bytes, payload_bytes, json_len)
        asar_path = Path(self.test_dir) / "app.asar"
        with open(asar_path, "wb") as f:
            f.write(prefix)
            f.write(padded_json)
            # Data contents begin at base_offset (8 + header_bytes)
            f.seek(8 + header_bytes)
            f.write(payload1)
            f.write(payload2)

        # Test inspection
        meta = asar_extractor.read_asar_header(asar_path)
        self.assertEqual(meta["header_bytes"], header_bytes)
        files, dirs = asar_extractor.flatten_asar_tree(meta["tree"])
        self.assertEqual(len(files), 2)
        self.assertEqual(len(dirs), 1)

        # Test extraction
        out_dir = Path(self.test_dir) / "unpacked"
        extract_res = asar_extractor.extract_asar(asar_path, out_dir)
        self.assertEqual(extract_res["extracted_files"], 2)
        self.assertTrue((out_dir / "hello.txt").is_file())
        self.assertTrue((out_dir / "dir" / "sub.txt").is_file())
        with open(out_dir / "hello.txt", "rb") as f:
            self.assertEqual(f.read(), payload1)
        with open(out_dir / "dir" / "sub.txt", "rb") as f:
            self.assertEqual(f.read(), payload2)

    def test_05_inventory_repo(self):
        # Create a mock repo tree
        repo_dir = Path(self.test_dir) / "mock_repo"
        repo_dir.mkdir()
        (repo_dir / "src").mkdir()
        with open(repo_dir / "src" / "index.ts", "w", encoding="utf-8") as f:
            f.write("console.log('hi');\nconst x = 10;\n")
        with open(repo_dir / "package.json", "w", encoding="utf-8") as f:
            f.write('{"name": "test"}\n')
        with open(repo_dir / "README.md", "w", encoding="utf-8") as f:
            f.write("# Test Repo\nDocumentation line\n")

        data = inventory_repo.scan_repository(repo_dir)
        self.assertEqual(data["total_files"], 3)
        self.assertIn("Node.js / JavaScript", data["detected_ecosystems"])
        self.assertIn("source_code", data["category_breakdown"])
        self.assertIn("documentation", data["category_breakdown"])
        self.assertIn("config_data", data["category_breakdown"])

if __name__ == "__main__":
    unittest.main()
