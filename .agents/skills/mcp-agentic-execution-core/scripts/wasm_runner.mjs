#!/usr/bin/env node
/**
 * wasm_runner.mjs — Enterprise WebAssembly (QuickJS) Isolated Sandbox Runner.
 * 
 * Part of agentic-execution-core v3.1.0 (Tier 1 Hardened Data Plane).
 * 
 * Features:
 * 1. Hardened WebAssembly isolation using QuickJS compiled to WASM.
 * 2. Strict physical memory limit (64 MB) and stack bounds (1 MB).
 * 3. Zero direct syscalls to host OS (fs and network blocked).
 * 4. Captures console.log and returns structured ExecutionResult JSON.
 * 5. Robust dynamic resolution across workspace node_modules.
 */

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const MEMORY_LIMIT_BYTES = 64 * 1024 * 1024; // 64 MB
const STACK_SIZE_BYTES = 1024 * 1024;        // 1 MB

function resolveQuickJS() {
  const candidateBases = [
    path.resolve(process.cwd(), 'dummy.js'),
    'k:/DeepSearch_LeadsResearch/package.json',
    'K:/DeepSearch_LeadsResearch/package.json',
    'k:/mcp-tools-fix/package.json',
    import.meta.url,
  ];

  for (const base of candidateBases) {
    try {
      const req = createRequire(base);
      const mod = req('quickjs-emscripten');
      if (mod && (mod.getQuickJS || mod.newQuickJSWASMModule)) {
        return mod;
      }
    } catch {
      // Continue to next candidate
    }
  }

  throw new Error("Cannot find package 'quickjs-emscripten' in candidate paths.");
}

async function run() {
  const args = process.argv.slice(2);
  let code = '';
  let timeoutMs = 5000;
  let maxOutputChars = 24000; // ~6,000 tokens hard output cap
  let codeFile = null;

  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--code' && args[i + 1]) {
      code = args[++i];
    } else if (args[i] === '--file' && args[i + 1]) {
      codeFile = args[++i];
    } else if (args[i] === '--timeout' && args[i + 1]) {
      timeoutMs = parseInt(args[++i], 10) || 5000;
    } else if (args[i] === '--max-output-chars' && args[i + 1]) {
      maxOutputChars = parseInt(args[++i], 10) || 24000;
    }
  }

  if (codeFile && fs.existsSync(codeFile)) {
    code = fs.readFileSync(codeFile, 'utf-8');
  } else if (!code && !process.stdin.isTTY) {
    try {
      code = fs.readFileSync(0, 'utf-8');
    } catch {
      // Ignored
    }
  }

  if (!code || !code.trim()) {
    console.log(JSON.stringify({
      success: false,
      output: '',
      result: null,
      error: 'Empty code payload provided to wasm_runner.',
      execution_ms: 0,
      runtime: 'quickjs-wasm'
    }));
    return;
  }

  const startTime = performance.now();
  const outputLogs = [];

  let qjsModule;
  try {
    qjsModule = resolveQuickJS();
  } catch (err) {
    const elapsed = performance.now() - startTime;
    console.log(JSON.stringify({
      success: false,
      output: '',
      result: null,
      error: `WASM runtime unavailable: ${err.message}`,
      execution_ms: elapsed,
      runtime: 'quickjs-wasm'
    }));
    return;
  }

  let qjs;
  try {
    qjs = await qjsModule.getQuickJS();
  } catch (err) {
    const elapsed = performance.now() - startTime;
    console.log(JSON.stringify({
      success: false,
      output: '',
      result: null,
      error: `Failed to initialize QuickJS WASM engine: ${err.message}`,
      execution_ms: elapsed,
      runtime: 'quickjs-wasm'
    }));
    return;
  }

  const formatBoundedOutput = () => {
    const joined = outputLogs.join('\n');
    if (joined.length > maxOutputChars) {
      return `${joined.slice(0, maxOutputChars)}\n--- TRUNCATED ---`;
    }
    return joined;
  };

  const vm = qjs.newContext();
  try {
    vm.runtime.setMemoryLimit(MEMORY_LIMIT_BYTES);
    vm.runtime.setMaxStackSize(STACK_SIZE_BYTES);

    // Enforce global wall-clock deadline inside QuickJS runtime (prevents CPU infinite loops)
    const deadlineMs = Date.now() + timeoutMs;
    const interruptFn =
      typeof qjsModule.shouldInterruptAfterDeadline === 'function'
        ? qjsModule.shouldInterruptAfterDeadline(deadlineMs)
        : () => Date.now() > deadlineMs;
    vm.runtime.setInterruptHandler(interruptFn);

    let totalChars = 0;
    let truncatedLogs = false;

    // Setup captured console.log with bounded output buffer
    const logHandle = vm.newFunction('__log', (...logArgs) => {
      if (truncatedLogs) return;
      const dumped = logArgs.map(a => {
        try {
          const val = vm.dump(a);
          return typeof val === 'object' ? JSON.stringify(val) : String(val);
        } catch {
          return String(a);
        }
      });
      const line = dumped.join(' ');
      if (totalChars + line.length > maxOutputChars) {
        const remaining = Math.max(0, maxOutputChars - totalChars);
        if (remaining > 0) outputLogs.push(line.slice(0, remaining));
        outputLogs.push('--- TRUNCATED ---');
        truncatedLogs = true;
        return;
      }
      totalChars += line.length + 1;
      outputLogs.push(line);
    });
    vm.setProp(vm.global, '__log', logHandle);
    logHandle.dispose();

    // Create console shim in sandbox
    const consoleRes = vm.evalCode(`
      globalThis.console = {
        log: (...args) => globalThis.__log(...args),
        info: (...args) => globalThis.__log(...args),
        warn: (...args) => globalThis.__log(...args),
        error: (...args) => globalThis.__log(...args)
      };
      globalThis.print = (...args) => globalThis.__log(...args);
    `);
    if (consoleRes.error) {
      if (consoleRes.error.alive) consoleRes.error.dispose();
    }
    if (consoleRes.value && consoleRes.value.alive) {
      consoleRes.value.dispose();
    }

    // Execute code
    const res = vm.evalCode(code);
    const elapsed = performance.now() - startTime;

    if (res.error) {
      let errStr = 'Unknown evaluation error';
      try {
        errStr = vm.dump(res.error);
        if (typeof errStr === 'object' && errStr !== null) {
          errStr = errStr.message || JSON.stringify(errStr);
        }
      } catch (dumpErr) {
        errStr = String(dumpErr);
      }
      if (res.error.alive) res.error.dispose();

      console.log(JSON.stringify({
        success: false,
        output: formatBoundedOutput(),
        result: null,
        error: String(errStr),
        execution_ms: Math.round(elapsed * 100) / 100,
        runtime: 'quickjs-wasm'
      }));
      return;
    }

    let finalVal = null;
    if (res.value) {
      try {
        finalVal = vm.dump(res.value);
      } catch {
        finalVal = null;
      }
      if (res.value.alive) res.value.dispose();
    }

    console.log(JSON.stringify({
      success: true,
      output: formatBoundedOutput(),
      result: finalVal,
      error: null,
      execution_ms: Math.round(elapsed * 100) / 100,
      runtime: 'quickjs-wasm'
    }));

  } catch (execErr) {
    const elapsed = performance.now() - startTime;
    console.log(JSON.stringify({
      success: false,
      output: formatBoundedOutput(),
      result: null,
      error: execErr.message || String(execErr),
      execution_ms: Math.round(elapsed * 100) / 100,
      runtime: 'quickjs-wasm'
    }));
  } finally {
    try {
      vm.runtime.removeInterruptHandler();
    } catch {
      // Ignore if runtime already torn down
    }
    try {
      vm.dispose();
    } catch {
      // Disposed
    }
  }
}

run().catch(err => {
  console.log(JSON.stringify({
    success: false,
    output: '',
    result: null,
    error: `Fatal sandbox failure: ${err.message}`,
    execution_ms: 0,
    runtime: 'quickjs-wasm'
  }));
  process.exit(1);
});
