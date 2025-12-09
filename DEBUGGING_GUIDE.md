# VMware-VMX Debugging with WinDbg + IDA Pro

This guide explains how to attach WinDbg to a running vmware-vmx process while using IDA Pro to display pseudocode for comprehensive reverse engineering and debugging.

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Quick Start](#quick-start)
4. [Detailed Workflow](#detailed-workflow)
5. [Common Use Cases](#common-use-cases)
6. [Tips & Tricks](#tips--tricks)
7. [Troubleshooting](#troubleshooting)

## Overview

This setup allows you to:
- **Static Analysis (IDA Pro)**: View disassembly, pseudocode, and understand program structure
- **Dynamic Analysis (WinDbg)**: Debug the running process, set breakpoints, inspect memory
- **Synchronized Debugging**: Correlate runtime behavior with static code analysis

## Prerequisites

### Required Tools

1. **WinDbg** (Windows Debugging Tools)
   - Download from [Microsoft](https://docs.microsoft.com/en-us/windows-hardware/drivers/debugger/)
   - Part of Windows SDK or standalone WinDbg Preview from Microsoft Store
   - Location: `C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\windbg.exe`

2. **IDA Pro** (or IDA Free)
   - Download from [Hex-Rays](https://hex-rays.com/ida-pro/)
   - IDA Free is sufficient for basic analysis
   - Requires 64-bit version for vmware-vmx (ida64.exe)

3. **VMware Workstation or Player**
   - Must have a running VM to debug the vmware-vmx process

### Python Environment

```bash
python -m pip install -r requirements.txt
```

## Quick Start

### Method 1: Automated Setup (Recommended)

```bash
# Full setup (both WinDbg and IDA)
python vmware_debug_setup.py

# Only attach WinDbg
python vmware_debug_setup.py --windbg-only --pid 12345

# Only launch IDA
python vmware_debug_setup.py --ida-only

# Specify custom paths
python vmware_debug_setup.py --ida-path "C:\IDA\ida64.exe" --windbg-path "C:\WinDbg\windbg.exe"
```

### Method 2: Manual Setup

#### Step 1: Start a Virtual Machine
```
1. Open VMware Workstation/Player
2. Power on a virtual machine
3. The vmware-vmx process will start
```

#### Step 2: Find vmware-vmx Process
```cmd
# Windows Command Prompt
tasklist | findstr vmware-vmx

# PowerShell
Get-Process vmware-vmx

# Note the PID (Process ID)
```

#### Step 3: Launch IDA Pro
```cmd
# Open vmware-vmx.exe in IDA
"C:\Program Files\IDA Pro 7.x\ida64.exe" "C:\Program Files (x86)\VMware\VMware Workstation\x64\vmware-vmx.exe"

# Wait for auto-analysis to complete
```

#### Step 4: Attach WinDbg
```cmd
# Attach to running process
"C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\windbg.exe" -p <PID>
```

## Detailed Workflow

### Phase 1: Static Analysis in IDA Pro

1. **Initial Analysis**
   ```
   - Wait for IDA auto-analysis to complete (progress bar at bottom)
   - Go to Functions window (Shift+F3)
   - Look for interesting functions (search for keywords)
   ```

2. **View Pseudocode**
   ```
   - Navigate to a function
   - Press F5 to decompile to pseudocode
   - Right-click on functions/variables to rename
   - Add comments with ';' key
   ```

3. **Find Target Addresses**
   ```
   - Identify functions you want to break at
   - Note the address (e.g., 0x140001000)
   - Calculate offset from base: address - module_base
   ```

4. **Cross-Reference Analysis**
   ```
   - Press 'X' on a function to see callers
   - Use Ctrl+X to see where code/data is referenced
   - Build a call graph of interesting functions
   ```

### Phase 2: Dynamic Analysis in WinDbg

1. **Set Up Debugging Environment**
   ```windbg
   .sympath srv*c:\symbols*https://msdl.microsoft.com/download/symbols
   .reload
   lm                  # List loaded modules
   lm m vmware*        # List VMware modules
   ```

2. **Find Module Base Address**
   ```windbg
   lm m vmware-vmx
   # Example output:
   # start             end                 module name
   # 00007ff6`40000000 00007ff6`42000000   vmware_vmx
   ```

3. **Set Breakpoints**
   ```windbg
   # Method 1: Using offset from IDA
   bp vmware_vmx+0x1000    # Break at module_base + 0x1000

   # Method 2: Using absolute address
   bp 0x00007ff6`40001000

   # Method 3: Using function name (if symbols available)
   bp vmware_vmx!SomeFunction

   # Conditional breakpoint
   bp vmware_vmx+0x1000 ".if (rcx == 0x1234) {} .else {gc}"
   ```

4. **Continue Execution**
   ```windbg
   g                   # Go (continue execution)
   ```

5. **When Breakpoint Hits**
   ```windbg
   # View registers
   r                   # All registers
   r rax, rbx, rcx     # Specific registers

   # View call stack
   k                   # Stack trace
   kv                  # Verbose stack with params

   # View memory
   db rcx              # Dump bytes at address in RCX
   dq rsp              # Dump QWORDs at stack pointer
   du <address>        # Dump Unicode string
   da <address>        # Dump ASCII string

   # Disassemble
   u                   # Unassemble at current IP
   ub                  # Unassemble backwards
   u <address>         # Unassemble at address

   # Step through
   p                   # Step over (one instruction)
   t                   # Trace into (one instruction)
   pt                  # Step to next return
   pc                  # Step to next call
   ```

6. **Correlate with IDA Pseudocode**
   ```
   - Note the current address from WinDbg
   - Go to that address in IDA (press 'G' and enter address)
   - View pseudocode (F5) to understand the logic
   - Use WinDbg to inspect runtime values
   - Verify assumptions made in IDA analysis
   ```

### Phase 3: Synchronized Debugging

Example workflow for analyzing a specific feature:

```
1. Goal: Understand how VMware handles a specific VM instruction

2. In IDA:
   - Search for strings related to the feature (Alt+T)
   - Find functions that process the instruction
   - Analyze pseudocode to understand the logic
   - Identify key decision points
   - Note addresses of interest

3. In WinDbg:
   - Set breakpoint at instruction handler: bp vmware_vmx+0xABCD00
   - Continue execution: g
   - In VM, trigger the instruction (e.g., execute specific CPU instruction)
   - When WinDbg breaks:
     * Check register values: r
     * Dump relevant memory: db rcx L100
     * View call stack: k

4. Analysis:
   - Compare actual register values with IDA pseudocode expectations
   - Follow code paths based on runtime conditions
   - Set additional breakpoints on interesting branches
   - Document findings

5. Iterate:
   - Adjust analysis based on runtime behavior
   - Add comments in IDA based on observed behavior
   - Create WinDbg scripts for repeated analysis
```

## Common Use Cases

### Use Case 1: Analyzing VM Instruction Execution

**Goal**: Understand how a specific CPU instruction is emulated

```windbg
# 1. Find instruction handler in IDA
#    - Search for instruction mnemonic
#    - Identify handler function
#    - Note address: vmware_vmx+0x500000

# 2. Set breakpoint in WinDbg
bp vmware_vmx+0x500000

# 3. Configure breakpoint action
ba e 1 vmware_vmx+0x500000 "r; k; gc"  # Log registers & stack, continue

# 4. Run VM and collect data
g
```

### Use Case 2: Tracking Memory Access

**Goal**: Monitor access to a specific memory region

```windbg
# Hardware breakpoint on memory read/write
ba r4 0x12345678    # Break on 4-byte read
ba w4 0x12345678    # Break on 4-byte write
ba e 1 0x12345678   # Break on execution

# When it breaks
k                   # See who accessed it
r                   # Check registers
.frame; dv          # See local variables
```

### Use Case 3: Analyzing Function Parameters

**Goal**: Understand parameters passed to a function

```
1. In IDA:
   - View function pseudocode (F5)
   - Note parameter types and purposes
   - Check calling convention (x64: RCX, RDX, R8, R9, then stack)

2. In WinDbg:
   bp vmware_vmx+0x123456 ".printf \"Param1: %p, Param2: %p\\n\", @rcx, @rdx; gc"

3. Collect parameter values during execution
```

### Use Case 4: Memory Dump and Analysis

**Goal**: Dump and analyze a complex data structure

```windbg
# In IDA: Identify structure layout
# In WinDbg:

# Dump structure
dt vmware_vmx!SomeStruct <address>

# If no symbols, dump raw memory
dq <address> L20    # Dump 20 QWORDs

# Save to file for analysis
.writemem c:\dump.bin <address> L1000

# Compare with IDA's structure view
```

## Tips & Tricks

### IDA Pro Tips

1. **Quick Navigation**
   - `G`: Go to address
   - `Ctrl+E`: Enter expression (calculate addresses)
   - `Ctrl+S`: Search sequence of bytes
   - `Alt+T`: Text search in all strings
   - `Ctrl+F12`: Go to function by name

2. **Pseudocode Enhancement**
   - `N`: Rename variables for clarity
   - `Y`: Change function type/prototype
   - `/`: Add comment
   - `\`: Add repeatable comment
   - Right-click → "Convert to struct*" for pointer cleanup

3. **Collaboration with WinDbg**
   - Export addresses to file: Python script in IDA
   - Create address list for WinDbg breakpoint script
   - Use IDA Python to automate analysis

4. **Keyboard Shortcuts**
   - `Space`: Toggle graph/text view
   - `Esc`: Go back to previous location
   - `Ctrl+Enter`: Jump to operand
   - `Tab`: Switch between disassembly and pseudocode windows

### WinDbg Tips

1. **Efficient Breakpoints**
   ```windbg
   # List all breakpoints
   bl

   # Disable/Enable breakpoint
   bd 0        # Disable breakpoint 0
   be 0        # Enable breakpoint 0

   # Clear breakpoint
   bc 0        # Clear breakpoint 0
   bc *        # Clear all breakpoints

   # Conditional breakpoints
   bp address ".if (condition) {commands} .else {gc}"
   ```

2. **Logging and Automation**
   ```windbg
   # Log output to file
   .logopen c:\debug.log

   # Execute script
   $$>< c:\script.txt

   # Create breakpoint script
   bp address "r; k; du rcx; gc"
   ```

3. **Memory Search**
   ```windbg
   # Search for bytes
   s -b 0 L?7fffffff 90 90 90    # Search for NOP sled

   # Search for string
   s -a 0 L?7fffffff "error"     # ASCII string
   s -u 0 L?7fffffff "error"     # Unicode string
   ```

4. **Time Travel Debugging** (WinDbg Preview)
   ```windbg
   # Record execution
   .record

   # Navigate timeline
   g-          # Go back in time
   p-          # Step back
   ```

### Synchronization Tips

1. **Address Calculation Helper**
   ```python
   # In IDA Python Console
   ida_base = 0x140000000  # IDA's image base
   runtime_base = 0x7ff640000000  # WinDbg module base
   ida_address = 0x140123456

   offset = ida_address - ida_base
   windbg_address = runtime_base + offset
   print(f"WinDbg address: {hex(windbg_address)}")
   ```

2. **Export Symbols from IDA to WinDbg**
   ```python
   # IDA Script: Export function names
   with open("functions.txt", "w") as f:
       for ea in Functions():
           name = get_func_name(ea)
           offset = ea - get_imagebase()
           f.write(f"bp vmware_vmx+{offset:x}  # {name}\n")
   ```

3. **Keep Notes**
   - Document interesting addresses in both tools
   - Use IDA's comment feature (`;` key)
   - Use WinDbg `.echo` commands for logging
   - Maintain a separate notebook for findings

## Troubleshooting

### Issue: WinDbg Can't Attach to Process

**Symptoms**: Access denied or attach fails

**Solutions**:
```cmd
# Run WinDbg as Administrator
# Right-click → "Run as administrator"

# Check if process is protected
tasklist /m vmware-vmx.exe

# Disable antivirus temporarily
# Some AV products prevent debugging
```

### Issue: No Symbols in WinDbg

**Symptoms**: Functions show as memory addresses only

**Solutions**:
```windbg
# Set symbol path
.sympath srv*c:\symbols*https://msdl.microsoft.com/download/symbols
.reload /f

# Check symbol status
lm m vmware*
x vmware_vmx!*

# Note: vmware-vmx.exe typically has no public symbols
# You'll need to use addresses from IDA
```

### Issue: IDA Shows "sp-analysis failed"

**Symptoms**: Pseudocode quality is poor

**Solutions**:
```
1. Options → General → Analysis
   - Enable "Make final analysis pass"

2. Manually define function boundaries
   - Press 'P' at function start to create function

3. Fix stack pointer tracking
   - Edit → Functions → Set function type
   - Specify correct calling convention
```

### Issue: Address Mismatch Between IDA and WinDbg

**Symptoms**: Breakpoint doesn't hit where expected

**Solutions**:
```windbg
# Check ASLR
lm m vmware_vmx    # Note actual load address

# IDA may use different base
# Calculate offset = IDA_address - IDA_base
# WinDbg_address = Runtime_base + offset

# Example:
# IDA: 0x140001000 (base: 0x140000000)
# Runtime: 0x7ff640000000
# Offset: 0x1000
# WinDbg: bp 0x7ff640001000
```

### Issue: VM Crashes When Debugging

**Symptoms**: VM becomes unstable during debugging

**Solutions**:
```
1. Use non-invasive breakpoints
   - Use logging breakpoints that auto-continue
   - bp address "r; gc"

2. Minimize break time
   - Script your analysis
   - Collect data quickly

3. Use hardware breakpoints (limited to 4)
   - ba e 1 address

4. Consider snapshot/restore workflow
   - Take VM snapshot before debugging
   - Restore if VM becomes unstable
```

### Issue: IDA Takes Forever to Analyze

**Symptoms**: Initial analysis is very slow

**Solutions**:
```
1. Disable unneeded analyzers
   - Options → General → Analysis
   - Uncheck unnecessary plugins

2. Use quicker analysis mode
   - Load with "Manual Load" option
   - Define only functions of interest

3. Work in sections
   - Don't wait for full analysis
   - Navigate to specific addresses
   - Analyze on-demand (press 'C' or 'P')
```

## Advanced Techniques

### Scripting WinDbg

Create `analysis_script.wds`:
```windbg
.echo Starting automated analysis
.logopen c:\analysis.log

bp vmware_vmx+0x100000 "r; k; gc"
bp vmware_vmx+0x200000 "r; k; gc"

g

.logclose
.echo Analysis complete
```

Run: `windbg -p <PID> -c "$$>< analysis_script.wds"`

### IDA Python Integration

```python
# ida_export_addresses.py
import idaapi
import ida_funcs

def export_interesting_functions():
    with open("breakpoints.txt", "w") as f:
        for ea in Functions():
            name = ida_funcs.get_func_name(ea)
            if "handler" in name.lower() or "process" in name.lower():
                offset = ea - idaapi.get_imagebase()
                f.write(f"bp vmware_vmx+{offset:x}  # {name}\n")

export_interesting_functions()
print("Exported to breakpoints.txt")
```

### Remote Debugging

For kernel-level VMware debugging:
```
1. Set up two machines:
   - Host: Running VMware + WinDbg
   - Debugger: Running IDA + WinDbg as kernel debugger

2. Configure kernel debugging in VM
3. Use IDA remote debugging features
4. Synchronize user-mode and kernel-mode analysis
```

## References

- [WinDbg Documentation](https://docs.microsoft.com/en-us/windows-hardware/drivers/debugger/)
- [IDA Pro Documentation](https://hex-rays.com/products/ida/support/idadoc/)
- [VMware Internals](https://www.vmware.com/support/developer/)
- [Debugging Tools Comparison](https://www.hex-rays.com/products/ida/debugger/)

## Contributing

Found a useful technique? Please contribute to this guide!

## License

This guide is provided for educational and authorized security research purposes only.
