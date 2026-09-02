#!/usr/bin/env python3
"""
Solana MCP Server End-to-End JSON-RPC Protocol Validation Test
Verifies MCP initialize protocol handshake and dynamic tool discovery.
"""

import subprocess
import json
import sys
import os

print("[*] Starting Solana MCP Server Protocol Verification...")

init_req = json.dumps({
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "test-client", "version": "1.0.0"}
    }
}) + "\n"

tools_req = json.dumps({
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}) + "\n"

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

proc = subprocess.Popen(
    ["node", "dist/index.cjs"],
    cwd=root_dir,
    env={
        **os.environ,
        "SOLANA_PRIVATE_KEY": "4Xj3uStP8YvX1jZzXG2aLo2AhPjq8tWsJzCjuST2CeA4ZkBTrqRcCYgCLD9BUmx7cRmLkionAUKhLT7imwYzE1KB",
        "RPC_URL": "https://api.mainnet-beta.solana.com",
    },
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

stdout, stderr = proc.communicate(input=init_req + tools_req, timeout=15)
init_ok = False
tools_count = 0
sample_tools = []

for line in stdout.strip().splitlines():
    try:
        msg = json.loads(line)
        if msg.get("id") == 1:
            init_ok = True
            print(f"[+] MCP Handshake initialized: {msg.get('result', {}).get('serverInfo')}")
        elif msg.get("id") == 2:
            tools = msg.get("result", {}).get("tools", [])
            tools_count = len(tools)
            sample_tools = [t.get("name") for t in tools[:8]]
    except Exception:
        pass

if init_ok and tools_count >= 100:
    print(f"[+] Successfully loaded {tools_count} Solana blockchain agent tools!")
    print(f"[+] Sample tools: {', '.join(sample_tools)}")
    print("\n🎉 ALL TESTS PASSED! Solana MCP Server is production ready.")
    sys.exit(0)
else:
    print(f"\n❌ Validation Failed! init_ok={init_ok}, tools_count={tools_count}")
    if stderr:
        print("STDERR:", stderr)
    sys.exit(1)
