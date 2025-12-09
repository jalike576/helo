# VMware-VMX Debugging Toolkit

A comprehensive toolkit for reverse engineering and debugging VMware Workstation's `vmware-vmx.exe` process using WinDbg and IDA Pro in tandem.

## 🎯 Overview

This repository provides scripts, documentation, and workflows to enable **synchronized debugging** where:

- **IDA Pro** provides static analysis, pseudocode, and structural understanding
- **WinDbg** provides dynamic debugging, runtime state inspection, and execution control
- **Integration tools** seamlessly connect both environments

## ⚡ Quick Start

### Prerequisites

1. **WinDbg** (Windows Debugging Tools)
   - Download from [Microsoft](https://docs.microsoft.com/en-us/windows-hardware/drivers/debugger/)
   - Or install WinDbg Preview from Microsoft Store

2. **IDA Pro** (or IDA Free)
   - Download from [Hex-Rays](https://hex-rays.com/ida-pro/)
   - Use 64-bit version (ida64.exe) for vmware-vmx

3. **VMware Workstation or Player**
   - Required to have a running vmware-vmx process

4. **Python 3.x**
   ```bash
   python -m pip install -r requirements.txt
   ```

### 🚀 Fast Track Setup

```bash
# 1. Start a VM in VMware to create vmware-vmx process

# 2. Run the automated setup
python vmware_debug_setup.py

# This will:
#   - Find the vmware-vmx process
#   - Launch IDA Pro with the binary
#   - Attach WinDbg to the process
#   - Provide synchronized debugging instructions
```

## 📁 Repository Structure

```
.
├── vmware_debug_setup.py          # Main automation script
├── DEBUGGING_GUIDE.md             # Comprehensive debugging workflow guide
├── README.md                      # This file
│
├── windbg_scripts/                # WinDbg debugging scripts
│   ├── README_scripts.md          # WinDbg scripts documentation
│   ├── basic_setup.wds            # Initial setup script
│   ├── trace_calls.wds            # Function call tracing
│   ├── memory_monitor.wds         # Memory access monitoring
│   └── analyze_crash.wds          # Crash analysis automation
│
├── ida_scripts/                   # IDA Pro Python scripts
│   ├── README_ida.md              # IDA scripts documentation
│   ├── export_for_windbg.py       # Export addresses to WinDbg format
│   └── sync_with_windbg.py        # Generate WinDbg commands from IDA
│
├── streamlit_app.py               # Original streamlit app
└── requirements.txt               # Python dependencies
```

## 🔧 Main Components

### 1. vmware_debug_setup.py

**Purpose**: Automate the process of attaching WinDbg and launching IDA Pro

**Features**:
- Automatically finds running vmware-vmx processes
- Launches IDA Pro with the vmware-vmx binary
- Attaches WinDbg to the running process
- Provides comprehensive usage instructions

**Usage**:
```bash
# Full automated setup
python vmware_debug_setup.py

# Only attach WinDbg
python vmware_debug_setup.py --windbg-only --pid <PID>

# Only launch IDA
python vmware_debug_setup.py --ida-only

# Custom tool paths
python vmware_debug_setup.py \
    --ida-path "C:\IDA\ida64.exe" \
    --windbg-path "C:\WinDbg\windbg.exe"
```

### 2. WinDbg Scripts

Pre-configured WinDbg scripts for common debugging tasks:

| Script | Purpose |
|--------|---------|
| `basic_setup.wds` | Initialize debugging session with symbols and aliases |
| `trace_calls.wds` | Trace function calls with auto-logging |
| `memory_monitor.wds` | Monitor memory access using hardware breakpoints |
| `analyze_crash.wds` | Automatically analyze crashes and exceptions |

**See [windbg_scripts/README_scripts.md](windbg_scripts/README_scripts.md) for detailed documentation**

### 3. IDA Pro Scripts

Python scripts to export analysis from IDA and sync with WinDbg:

| Script | Purpose |
|--------|---------|
| `export_for_windbg.py` | Export functions as WinDbg breakpoint commands |
| `sync_with_windbg.py` | Generate WinDbg commands for current IDA address |

**See [ida_scripts/README_ida.md](ida_scripts/README_ida.md) for detailed documentation**

## 📖 Usage Workflows

### Workflow 1: First-Time Setup

```
1. Start VMware and power on a VM
   └─> This creates the vmware-vmx.exe process

2. Run the setup script:
   python vmware_debug_setup.py

3. Wait for IDA analysis to complete

4. WinDbg will attach automatically

5. Follow the on-screen instructions
```

### Workflow 2: Analyzing a Specific Function

**In IDA Pro:**
```
1. Search for function (Shift+F3 or Alt+T for strings)
2. Navigate to function of interest
3. Press F5 to view pseudocode
4. Run: File → Script file → sync_with_windbg.py
5. Copy the generated WinDbg commands
```

**In WinDbg:**
```
1. Paste and execute the breakpoint command
2. Continue execution: g
3. Trigger the function in the VM
4. When breakpoint hits:
   - View registers: r
   - View stack: k
   - Dump memory: db rcx L100
5. Correlate with IDA pseudocode
```

### Workflow 3: Tracing Execution

**Setup:**
```
1. In IDA: Identify functions to trace
2. Run export_for_windbg.py in IDA
3. Edit windbg_breakpoints.txt
4. Load in WinDbg: $$>< windbg_breakpoints.txt
```

**Execute:**
```
1. WinDbg: g (continue execution)
2. Perform actions in VM
3. WinDbg automatically logs function calls
4. Review log file for analysis
```

### Workflow 4: Investigating a Crash

**When vmware-vmx crashes:**
```
1. WinDbg will break on exception
2. Load analyze_crash.wds:
   $$>< windbg_scripts\analyze_crash.wds
3. Review automatic analysis
4. Note the faulting address
5. Open that address in IDA (press G)
6. Analyze pseudocode to understand the crash
```

## 🎓 Learning Path

1. **Start Here**: [DEBUGGING_GUIDE.md](DEBUGGING_GUIDE.md)
   - Complete introduction to synchronized debugging
   - Step-by-step tutorials
   - Common use cases
   - Troubleshooting guide

2. **WinDbg Mastery**: [windbg_scripts/README_scripts.md](windbg_scripts/README_scripts.md)
   - WinDbg command reference
   - Scripting examples
   - Advanced techniques

3. **IDA Integration**: [ida_scripts/README_ida.md](ida_scripts/README_ida.md)
   - IDA Python scripting
   - Export workflows
   - Address synchronization

## 🔍 Common Use Cases

### 1. Understanding VM Instruction Handling

```
Goal: See how VMware executes a specific CPU instruction

1. In IDA: Find instruction handler function
2. Generate WinDbg breakpoint
3. In WinDbg: Set breakpoint
4. In VM: Execute the instruction
5. Analyze runtime behavior vs pseudocode
```

### 2. Tracking Memory Operations

```
Goal: Monitor reads/writes to specific memory address

1. Identify memory address of interest
2. Set hardware breakpoint in WinDbg:
   ba w4 <address>
3. Trigger memory access in VM
4. When WinDbg breaks, check caller (k command)
5. Find caller in IDA and analyze
```

### 3. Analyzing Protocol Handlers

```
Goal: Understand VMware's protocol processing

1. Search for protocol strings in IDA
2. Find handler functions
3. Export to WinDbg breakpoints
4. Send protocol messages to VM
5. Trace execution and data flow
```

## ⚙️ Configuration

### Custom Paths

Edit `vmware_debug_setup.py` to customize default paths:

```python
class VMwareDebugger:
    def _find_ida(self):
        common_paths = [
            r"C:\Your\Custom\Path\ida64.exe",
            # ... add your paths
        ]
```

### Filter Keywords

Edit `ida_scripts/export_for_windbg.py` to change function filtering:

```python
keywords = ['your', 'custom', 'keywords']
export_windbg_breakpoints(filter_keywords=keywords)
```

## 🛡️ Important Notes

### Legal and Ethical Use

This toolkit is intended for:
- **Authorized security research**
- **Educational purposes**
- **Legitimate vulnerability research**
- **Understanding software internals**

**Do not use for**:
- Circumventing security measures
- Unauthorized access
- Malicious purposes

### Performance Considerations

- Debugging can slow down VM execution significantly
- Use logging breakpoints (with `gc`) to minimize interruption
- Consider hardware breakpoints (limited to 4) for better performance
- Take VM snapshots before intensive debugging

### Stability

- Excessive debugging may cause VM instability
- Save VM state frequently
- Use WinDbg's time-travel debugging for reproducibility
- Keep backup snapshots

## 🐛 Troubleshooting

### WinDbg Can't Attach

```
Solution: Run WinDbg as Administrator
Right-click → "Run as administrator"
```

### IDA Analysis is Slow

```
Solution:
1. Options → General → Analysis
2. Disable unused analyzers
3. Work in sections rather than full analysis
```

### Addresses Don't Match

```
Solution: ASLR may cause different base addresses
1. In WinDbg: lm m vmware_vmx (note base)
2. Calculate offset from IDA
3. Use: bp vmware_vmx+<offset>
```

**See [DEBUGGING_GUIDE.md#troubleshooting](DEBUGGING_GUIDE.md#troubleshooting) for more solutions**

## 📚 Resources

### Official Documentation
- [WinDbg Documentation](https://docs.microsoft.com/en-us/windows-hardware/drivers/debugger/)
- [IDA Pro Documentation](https://hex-rays.com/products/ida/support/idadoc/)
- [VMware Developer Resources](https://www.vmware.com/support/developer/)

### Debugging Techniques
- [Advanced Windows Debugging](https://www.oreilly.com/library/view/advanced-windows-debugging/9780321374462/)
- [The IDA Pro Book](https://nostarch.com/idapro2.htm)
- [Practical Reverse Engineering](https://www.wiley.com/en-us/Practical+Reverse+Engineering-p-9781118787311)

### Community
- [IDA Forum](https://hex-rays.com/forum/)
- [WinDbg Blog](https://docs.microsoft.com/en-us/archive/blogs/windbg/)
- [VMware Communities](https://communities.vmware.com/)

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Additional WinDbg scripts for specific scenarios
- Enhanced IDA Python scripts
- Better automation and integration
- Documentation improvements
- Bug fixes and optimizations

## ⚖️ License

This toolkit is provided for educational and authorized research purposes only.

## 🙏 Acknowledgments

- Microsoft for WinDbg
- Hex-Rays for IDA Pro
- VMware for their virtualization technology
- The reverse engineering community

## 📧 Support

For issues, questions, or contributions:
- Open an issue in the repository
- Check [DEBUGGING_GUIDE.md](DEBUGGING_GUIDE.md) for detailed help
- Review script-specific READMEs for targeted assistance

---

## 🎯 Quick Reference

### Essential WinDbg Commands
```windbg
lm                      # List modules
bp <address>            # Set breakpoint
g                       # Continue
k                       # Call stack
r                       # Registers
db/dq <addr>           # Dump memory
u <addr>               # Disassemble
```

### Essential IDA Shortcuts
```
F5                     # Decompile to pseudocode
G                      # Go to address
X                      # Cross-references
N                      # Rename
Space                  # Toggle graph/text view
```

### Quick Setup Reminder
```bash
1. Start VM → vmware-vmx process runs
2. python vmware_debug_setup.py
3. In IDA: Wait for analysis, press F5 on functions
4. In WinDbg: Set breakpoints, use 'g' to continue
5. Correlate findings between both tools
```

---

**Happy Debugging! 🚀**
