# WinDbg Scripts for VMware-VMX Debugging

This directory contains useful WinDbg scripts for debugging VMware-VMX processes.

## Available Scripts

### 1. basic_setup.wds
**Purpose**: Initialize a debugging session with proper configuration

**Features**:
- Sets up symbol paths
- Lists loaded VMware modules
- Creates useful aliases
- Displays helpful commands

**Usage**:
```cmd
windbg -p <PID> -c "$$>< windbg_scripts\basic_setup.wds"
```

### 2. trace_calls.wds
**Purpose**: Trace function calls at specific addresses

**Features**:
- Log function parameters
- Capture call stacks
- Conditional tracing
- Auto-continue execution

**Usage**:
1. Edit the script and add your target addresses from IDA
2. Load the script:
```cmd
windbg -p <PID> -c "$$>< windbg_scripts\trace_calls.wds"
```

**Example Breakpoint Formats**:
```windbg
$$ Trace with parameters
bp vmware_vmx+0x100000 ".echo === Function Entry ===; r rcx, rdx, r8, r9; k 5; gc"

$$ Conditional trace
bp vmware_vmx+0x200000 ".if (rcx != 0) {.echo Non-null; r} .else {.echo Null}; gc"

$$ Trace with memory dump
bp vmware_vmx+0x300000 "db rcx L20; gc"
```

### 3. memory_monitor.wds
**Purpose**: Monitor memory access using hardware breakpoints

**Features**:
- Track read/write access to memory addresses
- Monitor code execution
- Hardware breakpoints (up to 4 concurrent)
- Auto-logging of access patterns

**Usage**:
1. Edit the script and set your target memory addresses
2. Load the script:
```cmd
windbg -p <PID> -c "$$>< windbg_scripts\memory_monitor.wds"
```

**Breakpoint Types**:
```windbg
ba r4  <address>    # Read access (4 bytes)
ba w4  <address>    # Write access (4 bytes)
ba rw4 <address>    # Read or Write access (4 bytes)
ba e 1 <address>    # Execution breakpoint
```

### 4. analyze_crash.wds
**Purpose**: Automatically analyze crashes or exceptions

**Features**:
- Run !analyze -v for automatic analysis
- Display exception information
- Show call stack and registers
- Dump relevant memory
- Provide next steps

**Usage**:
```cmd
$$ When process crashes or hits exception
.load crash_dump.dmp
$$>< windbg_scripts\analyze_crash.wds
```

Or in live debugging:
```windbg
$$ When exception occurs
sxe av           $$ Break on access violation
g                $$ Wait for exception
$$>< windbg_scripts\analyze_crash.wds
```

## Creating Custom Scripts

### Script Structure

```windbg
$$
$$ Script Title
$$ Description
$$ Usage instructions
$$

.echo ============================================================
.echo Script Name
.echo ============================================================

$$ Your commands here
.echo [*] Step 1...
command1

.echo [*] Step 2...
command2

.echo [+] Complete
```

### Useful WinDbg Commands for Scripts

**Control Flow**:
```windbg
.if (condition) {commands}          # Conditional execution
.for (init; condition; step) {cmd}  # Loop
.foreach /f (var "cmd") {cmds}      # Iterate over command output
```

**Aliases and Variables**:
```windbg
as aliasname value                  # Create string alias
ad aliasname                        # Delete alias
r $t0 = expression                  # Set pseudo-register
```

**Output and Logging**:
```windbg
.echo message                       # Print message
.printf "format", args              # Formatted print
.logopen file                       # Start logging
.logclose                           # Stop logging
```

**Breakpoint Actions**:
```windbg
bp address "commands; gc"           # Auto-continue breakpoint
bp address "commands; .if (cond) {} .else {gc}"  # Conditional stop
```

## Integration with IDA Pro

### Workflow: Export Addresses from IDA

1. In IDA Python console:
```python
import idaapi
import ida_funcs

def export_for_windbg():
    with open("breakpoints.txt", "w") as f:
        for ea in Functions():
            name = ida_funcs.get_func_name(ea)
            if "interesting" in name.lower():
                offset = ea - idaapi.get_imagebase()
                f.write(f'bp vmware_vmx+{offset:x} ".echo {name}; k 3; gc"\n')

export_for_windbg()
```

2. Copy breakpoints.txt content to your WinDbg script

### Workflow: Calculate Runtime Addresses

```python
# In IDA
ida_address = 0x140001000
ida_base = idaapi.get_imagebase()  # e.g., 0x140000000
offset = ida_address - ida_base     # 0x1000

# In WinDbg
# lm m vmware_vmx  # Get runtime base, e.g., 0x7ff640000000
# bp 7ff640000000+1000
```

## Advanced Techniques

### 1. Conditional Breakpoint with Context

```windbg
bp vmware_vmx+0x123456 ".if (poi(rcx) == 0x1234) {
    .echo === Condition met ===;
    r;
    k;
    db rcx L100;
    .echo;
    } .else {gc}"
```

### 2. Function Parameter Logging

```windbg
$$ x64 calling convention: RCX, RDX, R8, R9, then stack
bp vmware_vmx+0x123456 ".printf \"Call: Param1=%p Param2=%p Param3=%p Param4=%p\", @rcx, @rdx, @r8, @r9; gc"
```

### 3. Return Value Tracking

```windbg
bp vmware_vmx+0x123456 "pt; .printf \"Return: %p\", @rax; gc"
```

### 4. String Parameter Logging

```windbg
$$ Unicode string
bp vmware_vmx+0x123456 ".echo === Function Call ===; du rcx; k 3; gc"

$$ ASCII string
bp vmware_vmx+0x123456 ".echo === Function Call ===; da rcx; k 3; gc"
```

### 5. Structured Data Logging

```windbg
bp vmware_vmx+0x123456 "
    .echo === Structure Dump ===;
    dq rcx L10;                    $$ Dump as QWORDs
    dt -r vmware_vmx!SomeStruct rcx;  $$ If symbols available
    gc"
```

## Tips

1. **Use gc (go continue) for non-intrusive tracing**
   - Add `gc` at the end of breakpoint commands to auto-continue
   - This allows you to log without interrupting execution

2. **Limit output with .if conditions**
   - Use conditions to only log interesting cases
   - Reduces log file size and noise

3. **Use .logopen/.logclose for long traces**
   - Save output to file for later analysis
   - Parse log files with scripts

4. **Test breakpoints before automation**
   - Manually verify breakpoint logic
   - Then convert to script format

5. **Comment your scripts**
   - Use `$$` for comments
   - Document what each breakpoint does
   - Include example addresses

## Troubleshooting

**Problem**: Script doesn't load
```
Solution: Check file path and use absolute paths if needed
windbg -c "$$>< c:\full\path\to\script.wds"
```

**Problem**: Breakpoints not hitting
```
Solution: Verify addresses with lm command
lm m vmware_vmx        # Check actual base address
bp vmware_vmx+offset   # Use module+offset format
```

**Problem**: Too much output
```
Solution: Add conditions to filter output
.if (condition) {log} .else {gc}
```

**Problem**: Script runs too slow
```
Solution: Minimize logging, use hardware breakpoints
ba instead of bp for better performance
```

## References

- [WinDbg Script Commands](https://docs.microsoft.com/en-us/windows-hardware/drivers/debugger/using-debugger-commands)
- [Breakpoint Syntax](https://docs.microsoft.com/en-us/windows-hardware/drivers/debugger/setting-breakpoints)
- [WinDbg Scripting](https://docs.microsoft.com/en-us/windows-hardware/drivers/debugger/debugger-command-program-examples)
