"""
IDA Pro Script: Export Addresses for WinDbg
============================================

This script exports function addresses from IDA Pro in a format
that can be used directly in WinDbg for setting breakpoints.

Usage:
    1. Load vmware-vmx.exe in IDA Pro
    2. Wait for analysis to complete
    3. File → Script File → Select this script
    4. Output will be saved to windbg_breakpoints.txt

Author: Generated for VMware-VMX debugging
"""

import idaapi
import ida_funcs
import ida_name
import ida_segment
import idc
from pathlib import Path


def get_image_base():
    """Get the image base address from IDA"""
    return idaapi.get_imagebase()


def get_all_functions():
    """Get all functions in the binary"""
    functions = []
    for ea in idautils.Functions():
        func = ida_funcs.get_func(ea)
        if func:
            name = ida_funcs.get_func_name(ea)
            functions.append({
                'address': ea,
                'name': name,
                'size': func.size()
            })
    return functions


def filter_interesting_functions(functions, keywords=None):
    """Filter functions based on keywords"""
    if keywords is None:
        keywords = ['handle', 'process', 'execute', 'parse', 'dispatch',
                   'vm', 'cpu', 'instruction', 'io', 'memory']

    interesting = []
    for func in functions:
        name_lower = func['name'].lower()
        if any(keyword in name_lower for keyword in keywords):
            interesting.append(func)

    return interesting


def export_windbg_breakpoints(output_file='windbg_breakpoints.txt',
                              filter_keywords=None,
                              include_all=False):
    """
    Export function addresses as WinDbg breakpoint commands

    Args:
        output_file: Output file path
        filter_keywords: List of keywords to filter functions
        include_all: If True, export all functions
    """
    print("[*] Exporting addresses for WinDbg...")

    image_base = get_image_base()
    print(f"[*] Image base: {hex(image_base)}")

    all_functions = get_all_functions()
    print(f"[*] Total functions: {len(all_functions)}")

    if include_all:
        functions_to_export = all_functions
    else:
        functions_to_export = filter_interesting_functions(all_functions, filter_keywords)
        print(f"[*] Interesting functions: {len(functions_to_export)}")

    with open(output_file, 'w') as f:
        f.write("$$\n")
        f.write("$$ WinDbg Breakpoints - Exported from IDA Pro\n")
        f.write(f"$$ Image base in IDA: {hex(image_base)}\n")
        f.write(f"$$ Total breakpoints: {len(functions_to_export)}\n")
        f.write("$$\n")
        f.write("$$ Usage in WinDbg:\n")
        f.write("$$   1. Attach to vmware-vmx process\n")
        f.write("$$   2. Run: lm m vmware_vmx (note the runtime base address)\n")
        f.write("$$   3. Load this script: $$>< windbg_breakpoints.txt\n")
        f.write("$$\n\n")

        f.write(".echo ============================================================\n")
        f.write(".echo Setting breakpoints from IDA Pro export\n")
        f.write(".echo ============================================================\n")
        f.write(".echo.\n\n")

        for func in sorted(functions_to_export, key=lambda x: x['address']):
            offset = func['address'] - image_base
            name = func['name']

            # Write breakpoint command
            f.write(f"$$ {name}\n")
            f.write(f'bp vmware_vmx+{offset:x} ".echo === {name} ===; k 3; gc"\n\n')

        f.write('.echo.\n')
        f.write(f'.echo [+] {len(functions_to_export)} breakpoints set\n')
        f.write('.echo Press Ctrl+Break to stop tracing\n')
        f.write('.echo.\n')

    print(f"[+] Exported {len(functions_to_export)} breakpoints to {output_file}")
    return output_file


def export_address_map(output_file='address_map.txt'):
    """
    Export a simple address map for reference

    Format: offset | name | size
    """
    print("[*] Exporting address map...")

    image_base = get_image_base()
    all_functions = get_all_functions()

    with open(output_file, 'w') as f:
        f.write(f"# VMware-VMX Address Map\n")
        f.write(f"# Image base: {hex(image_base)}\n")
        f.write(f"# Format: Offset | IDA Address | Name | Size\n")
        f.write("#" + "="*80 + "\n\n")

        for func in sorted(all_functions, key=lambda x: x['address']):
            offset = func['address'] - image_base
            f.write(f"{offset:08x} | {func['address']:016x} | {func['name']:50} | {func['size']:6} bytes\n")

    print(f"[+] Exported address map to {output_file}")
    return output_file


def export_interesting_strings(output_file='interesting_strings.txt'):
    """
    Export interesting strings that might be useful for debugging
    """
    print("[*] Searching for interesting strings...")

    strings = []

    # Iterate through all strings in the binary
    for s in idautils.Strings():
        str_value = str(s)
        str_lower = str_value.lower()

        # Look for interesting keywords
        keywords = ['error', 'fail', 'debug', 'warning', 'exception',
                   'invalid', 'assert', 'panic', 'vm', 'cpu', 'memory']

        if any(keyword in str_lower for keyword in keywords):
            # Get references to this string
            refs = []
            for xref in idautils.DataRefsTo(s.ea):
                func = ida_funcs.get_func(xref)
                if func:
                    refs.append(hex(func.start_ea))

            strings.append({
                'address': s.ea,
                'value': str_value,
                'refs': refs
            })

    with open(output_file, 'w') as f:
        f.write("# Interesting Strings in VMware-VMX\n")
        f.write("#" + "="*80 + "\n\n")

        for s in strings:
            f.write(f"Address: {hex(s['address'])}\n")
            f.write(f"String:  {s['value']}\n")
            if s['refs']:
                f.write(f"Used in: {', '.join(s['refs'])}\n")
            f.write("\n")

    print(f"[+] Exported {len(strings)} interesting strings to {output_file}")
    return output_file


def export_call_graph(function_name, output_file='call_graph.txt', depth=3):
    """
    Export call graph for a specific function

    Args:
        function_name: Name of the function to analyze
        output_file: Output file path
        depth: Maximum depth to traverse
    """
    print(f"[*] Analyzing call graph for {function_name}...")

    # Find the function
    func_ea = idc.get_name_ea_simple(function_name)
    if func_ea == idaapi.BADADDR:
        print(f"[!] Function {function_name} not found")
        return None

    image_base = get_image_base()

    def get_callees(ea, current_depth=0):
        """Recursively get callees"""
        if current_depth >= depth:
            return []

        func = ida_funcs.get_func(ea)
        if not func:
            return []

        callees = []
        for item in idautils.FuncItems(ea):
            for xref in idautils.CodeRefsFrom(item, 0):
                called_func = ida_funcs.get_func(xref)
                if called_func and called_func.start_ea != ea:
                    name = ida_funcs.get_func_name(called_func.start_ea)
                    offset = called_func.start_ea - image_base

                    callees.append({
                        'address': called_func.start_ea,
                        'offset': offset,
                        'name': name,
                        'depth': current_depth + 1,
                        'subcalls': get_callees(called_func.start_ea, current_depth + 1)
                    })

        return callees

    callees = get_callees(func_ea)

    with open(output_file, 'w') as f:
        f.write(f"# Call Graph for {function_name}\n")
        f.write(f"# Starting address: {hex(func_ea)}\n")
        f.write(f"# Maximum depth: {depth}\n")
        f.write("#" + "="*80 + "\n\n")

        def write_tree(calls, indent=0):
            for call in calls:
                prefix = "  " * indent + "└─ "
                f.write(f"{prefix}{call['name']} (+{call['offset']:x})\n")
                if call['subcalls']:
                    write_tree(call['subcalls'], indent + 1)

        f.write(f"{function_name} (+{func_ea - image_base:x})\n")
        write_tree(callees, 1)

    print(f"[+] Exported call graph to {output_file}")
    return output_file


def calculate_windbg_address(ida_address, runtime_base=None):
    """
    Calculate WinDbg address from IDA address

    Args:
        ida_address: Address in IDA (e.g., 0x140001000)
        runtime_base: Runtime base address from WinDbg lm command
                     If None, will just return offset

    Returns:
        String with WinDbg breakpoint command
    """
    image_base = get_image_base()
    offset = ida_address - image_base

    if runtime_base:
        windbg_address = runtime_base + offset
        return f"bp {windbg_address:x}  $$ Offset: +{offset:x}"
    else:
        return f"bp vmware_vmx+{offset:x}"


def main():
    """Main function - exports all useful information"""
    print("="*60)
    print("IDA Pro to WinDbg Export Tool")
    print("="*60)
    print()

    # Export breakpoints for interesting functions
    export_windbg_breakpoints(
        output_file='windbg_breakpoints.txt',
        include_all=False
    )

    # Export full address map
    export_address_map('address_map.txt')

    # Export interesting strings
    export_interesting_strings('interesting_strings.txt')

    print()
    print("="*60)
    print("[+] Export complete!")
    print("="*60)
    print()
    print("Generated files:")
    print("  - windbg_breakpoints.txt : WinDbg script with breakpoints")
    print("  - address_map.txt        : Complete function address map")
    print("  - interesting_strings.txt: Useful strings and references")
    print()
    print("Next steps:")
    print("  1. In WinDbg: Attach to vmware-vmx process")
    print("  2. Run: lm m vmware_vmx")
    print("  3. Load breakpoints: $$>< windbg_breakpoints.txt")
    print()


# Run main function
if __name__ == '__main__':
    main()
else:
    # When loaded as a script in IDA
    main()
