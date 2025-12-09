# IDA Pro Scripts for WinDbg Integration

This directory contains IDA Pro Python scripts to help synchronize your static analysis in IDA with dynamic debugging in WinDbg.

## Scripts Overview

### 1. export_for_windbg.py
**Purpose**: Export function addresses and analysis data from IDA in WinDbg-compatible format

**Features**:
- Export all or filtered functions as WinDbg breakpoint commands
- Generate complete address map for reference
- Find and export interesting strings with cross-references
- Export call graphs for specific functions

**Usage**:
```
1. Load vmware-vmx.exe in IDA Pro
2. Wait for auto-analysis to complete
3. File → Script file → Select export_for_windbg.py
4. Check the output files in IDA directory
```

**Output Files**:
- `windbg_breakpoints.txt` - Ready-to-use WinDbg script
- `address_map.txt` - Complete function listing with addresses
- `interesting_strings.txt` - Error messages, debug strings, etc.

**Customization**:
Edit the `main()` function to change export settings:
```python
# Export only filtered functions (default)
export_windbg_breakpoints(include_all=False)

# Export all functions
export_windbg_breakpoints(include_all=True)

# Custom filter keywords
export_windbg_breakpoints(
    filter_keywords=['vm', 'cpu', 'io', 'memory']
)
```

### 2. sync_with_windbg.py
**Purpose**: Generate WinDbg commands for your current location in IDA

**Features**:
- Instant WinDbg commands for current address
- Function parameter analysis
- Memory and disassembly commands
- Auto-generate call trace scripts
- Copy commands to clipboard

**Usage**:
```
Method 1: Run as script
  1. Navigate to interesting address in IDA
  2. File → Script file → Select sync_with_windbg.py
  3. Copy commands from Output window

Method 2: Use quick functions in IDA Python console
  1. File → Script file → Select sync_with_windbg.py (loads functions)
  2. Navigate to address
  3. In Python console, type:
     bp()       # Generate basic breakpoint
     bpl()      # Generate breakpoint with logging
     offset()   # Show offset from base
```

**Quick Functions**:
```python
# Generate basic breakpoint command
>>> bp()
bp vmware_vmx+123456

# Generate breakpoint with logging
>>> bpl()
bp vmware_vmx+123456 ".echo === FunctionName ===; k 3; r; gc"

# Get offset of current address
>>> offset()
+123456

# Calculate runtime address (provide WinDbg base from 'lm' command)
>>> runtime(0x7ff640000000)
7ff640123456
```

## Complete Workflow Example

### Phase 1: Initial Analysis in IDA

```
1. Open vmware-vmx.exe in IDA Pro (64-bit)

2. Wait for auto-analysis (can take several minutes)

3. Run export_for_windbg.py:
   File → Script file → export_for_windbg.py

4. Check generated files:
   - windbg_breakpoints.txt (WinDbg script with all interesting functions)
   - address_map.txt (reference for all addresses)
   - interesting_strings.txt (useful strings)
```

### Phase 2: Identify Target Functions

```
1. Search for functions of interest:
   - Alt+T: Search strings (e.g., "instruction", "execute", "vm")
   - Shift+F3: Functions window
   - Ctrl+F: Search in current view

2. Navigate to interesting functions

3. Analyze pseudocode:
   - Press F5 to decompile
   - Press 'N' to rename variables
   - Press '/' to add comments

4. For each interesting function:
   - Navigate to function start
   - Run sync_with_windbg.py
   - Copy generated commands
   - Save to your WinDbg script
```

### Phase 3: Set Up Dynamic Debugging

```
1. Start a VM in VMware (to get vmware-vmx process)

2. Attach WinDbg to vmware-vmx:
   windbg -p <PID>

3. In WinDbg, get runtime base address:
   lm m vmware_vmx

   Example output:
   start            end              module name
   00007ff6`40000000 00007ff6`42000000   vmware_vmx

   Note: Runtime base = 0x7ff640000000

4. Load exported breakpoints:
   $$>< windbg_breakpoints.txt

5. Or set specific breakpoints from sync_with_windbg.py output
```

### Phase 4: Synchronized Analysis

```
1. Trigger target functionality in VM
   - Execute specific VM operation
   - Run particular instruction
   - Perform I/O operation

2. When WinDbg breaks:
   k              # Check call stack
   r              # View registers
   dq rsp L10     # Dump stack

3. Note the current address from WinDbg

4. In IDA:
   - Press 'G' (go to address)
   - Enter the address from WinDbg
   - Press F5 to see pseudocode
   - Understand the logic

5. Back in WinDbg:
   - Verify assumptions based on IDA pseudocode
   - Check actual values vs expected values
   - Set additional breakpoints if needed

6. Iterate:
   - Continue execution: g
   - Step through: p (step over), t (trace)
   - Correlate with IDA analysis
```

## Advanced Techniques

### 1. Export Specific Function Call Graph

Add to IDA Python console after loading `export_for_windbg.py`:

```python
# Export call graph for specific function
export_call_graph('MainVMExecutionLoop', 'vm_loop_calls.txt', depth=3)
```

### 2. Calculate Addresses Between Tools

```python
# In IDA Python console (after loading sync_with_windbg.py)

# Method 1: Get offset for any address
addr = 0x140123456  # Address from IDA
offset = address_to_offset(addr)
print(f"Offset: +{offset:x}")

# Method 2: Calculate runtime address
runtime_base = 0x7ff640000000  # From WinDbg 'lm' command
runtime_addr = runtime(runtime_base)
print(f"WinDbg: bp {runtime_addr:x}")
```

### 3. Batch Export Multiple Functions

```python
# In IDA, after loading export_for_windbg.py

# Define functions of interest
targets = [
    'VMInstructionHandler',
    'ProcessCPUInstruction',
    'HandleIOPort',
    'MemoryReadWrite'
]

# Export call graphs for each
for func_name in targets:
    export_call_graph(func_name, f'{func_name}_calls.txt', depth=2)
```

### 4. Filter by Module/Namespace

Edit `export_for_windbg.py` to add namespace filtering:

```python
def filter_by_namespace(functions, namespace):
    """Filter functions by namespace/module"""
    return [f for f in functions if namespace in f['name']]

# Usage in main():
vmx_funcs = filter_by_namespace(all_functions, 'VMX')
export_windbg_breakpoints_custom(vmx_funcs, 'vmx_breakpoints.txt')
```

### 5. Auto-Generate Documentation

```python
# In IDA Python console

def document_function(func_name):
    """Generate documentation for a function"""
    ea = idc.get_name_ea_simple(func_name)
    if ea == idaapi.BADADDR:
        return

    func = ida_funcs.get_func(ea)
    offset = ea - idaapi.get_imagebase()

    # Print documentation
    print(f"# {func_name}")
    print(f"- Address: {hex(ea)}")
    print(f"- Offset: +{offset:x}")
    print(f"- Size: {func.size()} bytes")
    print(f"- WinDbg: bp vmware_vmx+{offset:x}")
    print()

# Use it:
document_function('ImportantFunction')
```

## Tips and Best Practices

### IDA Pro Tips

1. **Keyboard Shortcuts for Efficiency**:
   - `G`: Jump to address
   - `X`: Cross-references to current item
   - `Ctrl+X`: Cross-references from current item
   - `N`: Rename function/variable
   - `Y`: Change function type
   - `;`: Add comment
   - `Space`: Toggle graph/text view
   - `Tab`: Switch between asm and pseudocode

2. **Using IDA Python Console**:
   ```
   File → Script command (Shift+F2)

   Useful for quick commands:
   - idc.here()  # Current address
   - idaapi.get_imagebase()  # Image base
   - ida_funcs.get_func_name(ea)  # Get function name
   ```

3. **Saving Your Work**:
   - IDA saves analysis in .idb file
   - Back up .idb regularly
   - Use version control for scripts

4. **Collaborative Analysis**:
   - Export address maps to share with team
   - Use consistent naming conventions
   - Document findings in IDA comments

### WinDbg Integration Tips

1. **Keep Address Reference Handy**:
   ```
   # Always start WinDbg session with:
   lm m vmware_vmx         # Note the base address
   .reload /f              # Reload symbols
   ```

2. **Use Module+Offset Format**:
   ```
   # Preferred (relocatable):
   bp vmware_vmx+123456

   # Less preferred (hardcoded):
   bp 0x7ff640123456
   ```

3. **Automate Repetitive Tasks**:
   - Save frequently used commands in .wds scripts
   - Use aliases: `as myalias command`
   - Create custom breakpoint actions

4. **Logging for Analysis**:
   ```windbg
   .logopen c:\analysis.log
   $$ Your debugging session
   .logclose

   # Parse log file later for patterns
   ```

### Synchronization Tips

1. **Maintain Address Mapping**:
   ```
   Create a reference file:
   IDA Base:    0x140000000
   Runtime Base: 0x7ff640000000
   Offset Diff:  Calculate as needed
   ```

2. **Verify Addresses**:
   ```windbg
   # In WinDbg, verify you're at right location
   u vmware_vmx+123456 L5

   # Compare with IDA disassembly
   # Instructions should match
   ```

3. **Document Your Findings**:
   - Create a findings.md file
   - Note interesting addresses and behaviors
   - Link IDA analysis with WinDbg observations

4. **Use Snapshots**:
   - Take VM snapshots before heavy debugging
   - Allows reproducible testing
   - Can revert if VM becomes unstable

## Troubleshooting

### Issue: Script won't load in IDA

**Solution**:
```
1. Check IDA Python version (Python 3.x required for modern IDA)
   File → Script command → print(sys.version)

2. Verify script has no syntax errors

3. Check file encoding (should be UTF-8)

4. Use absolute paths if loading from different directory
```

### Issue: Functions not exporting

**Solution**:
```
1. Wait for IDA auto-analysis to complete
   (Check progress bar at bottom)

2. Verify functions are recognized:
   View → Open subviews → Functions (Shift+F3)

3. If functions missing, manually create:
   - Navigate to function start
   - Press 'P' to create function
```

### Issue: Offset calculations wrong

**Solution**:
```python
# Verify image base
base = idaapi.get_imagebase()
print(f"Image base: {hex(base)}")

# Should typically be:
# - 0x140000000 for 64-bit executables
# - 0x400000 for 32-bit executables

# If wrong, use Edit → Segments → Rebase program
```

### Issue: Script runs slow

**Solution**:
```python
# Optimize exports by limiting scope

# Instead of:
for ea in idautils.Functions():  # All functions
    process(ea)

# Use:
interesting = filter_interesting_functions(functions)
for func in interesting:  # Only relevant ones
    process(func)
```

## Reference

### Common IDA Python Functions

```python
# Address operations
idaapi.get_imagebase()              # Get base address
idc.here()                          # Current cursor position
idc.get_name_ea_simple(name)        # Get address by name

# Function operations
ida_funcs.get_func(ea)              # Get function at address
ida_funcs.get_func_name(ea)         # Get function name
func.start_ea, func.end_ea          # Function bounds

# Cross-references
idautils.CodeRefsTo(ea, flow)       # Who calls this?
idautils.CodeRefsFrom(ea, flow)     # Who does this call?
idautils.DataRefsTo(ea)             # Data references

# Strings
idautils.Strings()                  # Iterate all strings

# Names and types
idc.set_name(ea, name)              # Rename
idc.get_type(ea)                    # Get type info
```

## Further Reading

- [IDA Python Documentation](https://hex-rays.com/products/ida/support/idapython_docs/)
- [IDC Functions Reference](https://hex-rays.com/products/ida/support/idadoc/162.shtml)
- [WinDbg Commands](https://docs.microsoft.com/en-us/windows-hardware/drivers/debugger/commands)
- [Debugging with IDA](https://hex-rays.com/products/ida/debugger/)

## Contributing

Improvements to these scripts are welcome! Common enhancements:
- Better filtering algorithms
- Additional export formats
- Integration with other tools
- Performance optimizations
