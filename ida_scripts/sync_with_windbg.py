"""
IDA Pro Script: Sync Current Address with WinDbg
=================================================

This script helps you quickly generate WinDbg commands for the
current address you're viewing in IDA Pro.

Usage:
    1. Navigate to an interesting address in IDA
    2. Run this script (Alt+F7)
    3. Copy the WinDbg commands from the output window

Features:
    - Generate breakpoint commands for current address
    - Calculate runtime addresses
    - Generate memory dump commands
    - Export function parameter information

Author: Generated for VMware-VMX debugging
"""

import idaapi
import ida_funcs
import ida_name
import idc
import ida_kernwin


def get_current_address():
    """Get the current cursor address in IDA"""
    return idc.here()


def get_image_base():
    """Get the image base address"""
    return idaapi.get_imagebase()


def address_to_offset(address):
    """Convert IDA address to offset from base"""
    return address - get_image_base()


def generate_breakpoint_commands(address, runtime_base=None):
    """
    Generate WinDbg breakpoint commands for an address

    Args:
        address: IDA address
        runtime_base: Optional runtime base address from WinDbg

    Returns:
        List of WinDbg command strings
    """
    offset = address_to_offset(address)
    commands = []

    # Get function name if available
    func = ida_funcs.get_func(address)
    func_name = ida_funcs.get_func_name(address) if func else "unknown"

    commands.append(f"$$ {func_name} at offset +{offset:x}")

    # Basic breakpoint
    if runtime_base:
        runtime_addr = runtime_base + offset
        commands.append(f"bp {runtime_addr:x}   $$ {func_name}")
    else:
        commands.append(f"bp vmware_vmx+{offset:x}   $$ {func_name}")

    # Breakpoint with logging
    commands.append(f'bp vmware_vmx+{offset:x} ".echo === {func_name} ===; k 3; r; gc"')

    # Hardware execution breakpoint
    if runtime_base:
        commands.append(f"ba e 1 {runtime_base + offset:x}   $$ Hardware BP")
    else:
        commands.append(f"ba e 1 vmware_vmx+{offset:x}   $$ Hardware BP")

    return commands


def generate_memory_commands(address):
    """Generate WinDbg memory dump commands"""
    offset = address_to_offset(address)
    commands = []

    commands.append(f"$$ Memory dump at +{offset:x}")
    commands.append(f"db vmware_vmx+{offset:x} L100    $$ Dump bytes")
    commands.append(f"dq vmware_vmx+{offset:x} L20     $$ Dump QWORDs")
    commands.append(f"du vmware_vmx+{offset:x}         $$ Dump Unicode string")
    commands.append(f"da vmware_vmx+{offset:x}         $$ Dump ASCII string")

    return commands


def generate_disassembly_commands(address):
    """Generate WinDbg disassembly commands"""
    offset = address_to_offset(address)
    commands = []

    commands.append(f"$$ Disassembly at +{offset:x}")
    commands.append(f"u vmware_vmx+{offset:x}          $$ Unassemble")
    commands.append(f"u vmware_vmx+{offset:x} L20      $$ Unassemble 20 instructions")
    commands.append(f"ub vmware_vmx+{offset:x}         $$ Unassemble backwards")

    return commands


def analyze_function_at_address(address):
    """
    Analyze function at given address and generate debugging info
    """
    func = ida_funcs.get_func(address)
    if not func:
        return ["$$ Not inside a function"]

    func_name = ida_funcs.get_func_name(func.start_ea)
    func_offset = address_to_offset(func.start_ea)
    func_size = func.size()

    info = []
    info.append(f"$$ Function: {func_name}")
    info.append(f"$$ Start:    +{func_offset:x} ({hex(func.start_ea)})")
    info.append(f"$$ Size:     {func_size} bytes (0x{func_size:x})")
    info.append(f"$$ End:      +{func_offset + func_size:x}")
    info.append("")

    # Analyze calling convention and parameters
    info.append("$$ Suggested breakpoint at function entry:")
    info.append(f'bp vmware_vmx+{func_offset:x} ".echo === {func_name} Entry ===; r rcx, rdx, r8, r9; k 5; gc"')
    info.append("")

    # Breakpoint at function exit
    info.append("$$ Breakpoint at function exit (check return value):")
    info.append(f'bp vmware_vmx+{func_offset:x} "pt; .echo === {func_name} Return ===; r rax; gc"')

    return info


def generate_call_trace_script(address):
    """
    Generate a WinDbg script to trace calls to/from this function
    """
    func = ida_funcs.get_func(address)
    if not func:
        return ["$$ Not inside a function"]

    func_name = ida_funcs.get_func_name(func.start_ea)
    func_offset = address_to_offset(func.start_ea)

    script = []
    script.append("$$")
    script.append(f"$$ Call Trace for {func_name}")
    script.append("$$")
    script.append("")
    script.append(".logopen c:\\trace_{}.log".format(func_name.replace('::', '_')))
    script.append("")
    script.append(f"$$ Entry breakpoint")
    script.append(f'bp vmware_vmx+{func_offset:x} "')
    script.append(f'    .echo ============================================================;')
    script.append(f'    .echo {func_name} ENTRY;')
    script.append(f'    .echo ============================================================;')
    script.append(f'    .echo Parameters (x64 calling convention):;')
    script.append(f'    .echo   RCX (arg1): @rcx;')
    script.append(f'    .echo   RDX (arg2): @rdx;')
    script.append(f'    .echo   R8  (arg3): @r8;')
    script.append(f'    .echo   R9  (arg4): @r9;')
    script.append(f'    .echo;')
    script.append(f'    .echo Call Stack:;')
    script.append(f'    k 5;')
    script.append(f'    .echo;')
    script.append(f'    gc"')
    script.append("")
    script.append(f"$$ Exit breakpoint (trace to return)")
    script.append(f'bp vmware_vmx+{func_offset:x} "')
    script.append(f'    pt;')
    script.append(f'    .echo ============================================================;')
    script.append(f'    .echo {func_name} EXIT;')
    script.append(f'    .echo ============================================================;')
    script.append(f'    .echo Return Value: @rax;')
    script.append(f'    .echo;')
    script.append(f'    gc"')
    script.append("")
    script.append("g")
    script.append("")
    script.append("$$ Press Ctrl+Break to stop tracing")

    return script


def copy_to_clipboard(text):
    """Copy text to clipboard (Windows only)"""
    try:
        import win32clipboard
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardText(text)
        win32clipboard.CloseClipboard()
        return True
    except:
        return False


def show_windbg_commands():
    """
    Main function - shows WinDbg commands for current address
    """
    current_addr = get_current_address()

    print("="*70)
    print("WinDbg Commands for Current Address")
    print("="*70)
    print()

    # Show current location
    print(f"IDA Address:  {hex(current_addr)}")
    print(f"Offset:       +{address_to_offset(current_addr):x}")
    print()

    # Function analysis
    print("Function Analysis:")
    print("-" * 70)
    for line in analyze_function_at_address(current_addr):
        print(line)
    print()

    # Breakpoint commands
    print("Breakpoint Commands:")
    print("-" * 70)
    for line in generate_breakpoint_commands(current_addr):
        print(line)
    print()

    # Memory commands
    print("Memory Commands:")
    print("-" * 70)
    for line in generate_memory_commands(current_addr):
        print(line)
    print()

    # Disassembly commands
    print("Disassembly Commands:")
    print("-" * 70)
    for line in generate_disassembly_commands(current_addr):
        print(line)
    print()

    # Generate trace script
    print("Call Trace Script:")
    print("-" * 70)
    trace_script = generate_call_trace_script(current_addr)
    for line in trace_script:
        print(line)

    # Save trace script to file
    func = ida_funcs.get_func(current_addr)
    if func:
        func_name = ida_funcs.get_func_name(func.start_ea).replace('::', '_')
        script_file = f"trace_{func_name}.wds"
        with open(script_file, 'w') as f:
            f.write('\n'.join(trace_script))
        print()
        print(f"[+] Trace script saved to: {script_file}")

    print()
    print("="*70)
    print("[+] Copy the commands above and use them in WinDbg")
    print("="*70)


# Quick helper functions that can be called from IDA command line

def bp():
    """Quick function: Generate basic breakpoint command"""
    addr = get_current_address()
    offset = address_to_offset(addr)
    cmd = f"bp vmware_vmx+{offset:x}"
    print(cmd)
    copy_to_clipboard(cmd)
    return cmd


def bpl():
    """Quick function: Generate breakpoint with logging"""
    addr = get_current_address()
    offset = address_to_offset(addr)
    func_name = ida_funcs.get_func_name(addr) or "func"
    cmd = f'bp vmware_vmx+{offset:x} ".echo === {func_name} ===; k 3; r; gc"'
    print(cmd)
    copy_to_clipboard(cmd)
    return cmd


def offset():
    """Quick function: Show offset of current address"""
    addr = get_current_address()
    off = address_to_offset(addr)
    result = f"+{off:x}"
    print(f"Offset: {result}")
    copy_to_clipboard(result)
    return result


def runtime(base):
    """
    Quick function: Calculate runtime address
    Usage: runtime(0x7ff640000000)
    """
    addr = get_current_address()
    off = address_to_offset(addr)
    runtime_addr = base + off
    result = f"{runtime_addr:x}"
    print(f"Runtime address: {result}")
    copy_to_clipboard(result)
    return runtime_addr


# Main execution
if __name__ == '__main__':
    show_windbg_commands()
else:
    # When loaded as script
    show_windbg_commands()
