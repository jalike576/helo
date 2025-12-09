"""
VMware-VMX WinDbg + IDA Pro Debugging Setup
============================================

This script helps set up a debugging workflow where:
1. WinDbg is attached to a running vmware-vmx process for dynamic debugging
2. IDA Pro is used simultaneously to analyze pseudocode and static structure

Usage:
    python vmware_debug_setup.py [--pid PID] [--ida-path PATH]
"""

import subprocess
import sys
import os
import argparse
import time
from pathlib import Path


class VMwareDebugger:
    def __init__(self, pid=None, ida_path=None, windbg_path=None):
        self.pid = pid
        self.ida_path = ida_path or self._find_ida()
        self.windbg_path = windbg_path or self._find_windbg()

    def _find_vmware_process(self):
        """Find running vmware-vmx process"""
        try:
            # Windows
            if sys.platform == 'win32':
                result = subprocess.run(
                    ['tasklist', '/FI', 'IMAGENAME eq vmware-vmx.exe', '/FO', 'CSV'],
                    capture_output=True,
                    text=True
                )
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    # Parse CSV output
                    processes = []
                    for line in lines[1:]:
                        parts = line.replace('"', '').split(',')
                        if len(parts) >= 2:
                            processes.append({
                                'name': parts[0],
                                'pid': parts[1],
                                'session': parts[2] if len(parts) > 2 else 'N/A',
                                'mem': parts[3] if len(parts) > 3 else 'N/A'
                            })
                    return processes
            # Linux
            else:
                result = subprocess.run(
                    ['pgrep', '-a', 'vmware-vmx'],
                    capture_output=True,
                    text=True
                )
                processes = []
                for line in result.stdout.strip().split('\n'):
                    if line:
                        parts = line.split(' ', 1)
                        processes.append({
                            'pid': parts[0],
                            'cmdline': parts[1] if len(parts) > 1 else ''
                        })
                return processes
        except Exception as e:
            print(f"[!] Error finding vmware-vmx process: {e}")
            return []

    def _find_ida(self):
        """Find IDA Pro installation"""
        common_paths = [
            r"C:\Program Files\IDA Pro 7.x\ida64.exe",
            r"C:\Program Files\IDA Pro 8.x\ida64.exe",
            r"C:\Program Files (x86)\IDA Pro 7.x\ida64.exe",
            r"C:\IDA\ida64.exe",
            "/opt/ida/ida64",
            str(Path.home() / "ida" / "ida64"),
        ]

        for path in common_paths:
            if os.path.exists(path):
                return path
        return None

    def _find_windbg(self):
        """Find WinDbg installation"""
        common_paths = [
            r"C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\windbg.exe",
            r"C:\Program Files\Windows Kits\10\Debuggers\x64\windbg.exe",
            r"C:\WinDbg\windbg.exe",
        ]

        for path in common_paths:
            if os.path.exists(path):
                return path
        return None

    def get_vmware_binary_path(self):
        """Get the path to vmware-vmx executable"""
        if sys.platform == 'win32':
            common_paths = [
                r"C:\Program Files (x86)\VMware\VMware Workstation\x64\vmware-vmx.exe",
                r"C:\Program Files\VMware\VMware Workstation\x64\vmware-vmx.exe",
            ]
            for path in common_paths:
                if os.path.exists(path):
                    return path
        else:
            # Linux paths
            result = subprocess.run(['which', 'vmware-vmx'], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        return None

    def attach_windbg(self):
        """Attach WinDbg to vmware-vmx process"""
        if not self.windbg_path:
            print("[!] WinDbg not found. Please install Windows Debugging Tools")
            print("    Download from: https://docs.microsoft.com/en-us/windows-hardware/drivers/debugger/")
            return False

        if not self.pid:
            processes = self._find_vmware_process()
            if not processes:
                print("[!] No vmware-vmx process found. Start a VM first.")
                return False

            print("[*] Found vmware-vmx processes:")
            for i, proc in enumerate(processes):
                print(f"    [{i}] PID: {proc['pid']}")

            if len(processes) == 1:
                self.pid = processes[0]['pid']
                print(f"[*] Auto-selecting PID: {self.pid}")
            else:
                choice = input("Select process number: ")
                self.pid = processes[int(choice)]['pid']

        print(f"[*] Attaching WinDbg to PID {self.pid}...")

        # Create WinDbg startup script
        script_content = """
.echo ==========================================
.echo VMware-VMX Debug Session Started
.echo ==========================================
.echo.
.echo Useful commands:
.echo   x vmware-vmx!*     - List all symbols
.echo   lm                  - List loaded modules
.echo   !process           - Show process info
.echo   bp <address>       - Set breakpoint
.echo   g                   - Continue execution
.echo   k                   - Show call stack
.echo.
.echo ==========================================
"""

        script_path = Path("windbg_init.txt")
        script_path.write_text(script_content)

        cmd = [
            self.windbg_path,
            '-p', str(self.pid),
            '-c', f'$$<{script_path.absolute()}'
        ]

        print(f"[*] Command: {' '.join(cmd)}")

        if sys.platform == 'win32':
            subprocess.Popen(cmd)
            print("[+] WinDbg launched!")
            return True
        else:
            print("[!] WinDbg is only available on Windows")
            return False

    def launch_ida(self):
        """Launch IDA Pro with vmware-vmx binary"""
        if not self.ida_path:
            print("[!] IDA Pro not found. Please specify path with --ida-path")
            return False

        vmware_path = self.get_vmware_binary_path()
        if not vmware_path:
            print("[!] vmware-vmx binary not found")
            vmware_path = input("Enter path to vmware-vmx.exe: ")

        print(f"[*] Launching IDA Pro with {vmware_path}...")

        if sys.platform == 'win32':
            subprocess.Popen([self.ida_path, vmware_path])
        else:
            subprocess.Popen([self.ida_path, vmware_path])

        print("[+] IDA Pro launched!")
        print("\n[*] Workflow tips:")
        print("    1. In IDA, navigate to functions you want to analyze")
        print("    2. Look at the pseudocode (F5) to understand the logic")
        print("    3. In WinDbg, set breakpoints at interesting addresses")
        print("    4. Use 'bp <address>' in WinDbg to break at IDA addresses")
        print("    5. Use 'g' to continue, 'k' for stack, 'dt' to dump types")

        return True

    def setup_synchronized_debugging(self):
        """Set up both tools for synchronized debugging"""
        print("\n" + "="*60)
        print("VMware-VMX Debugging Setup")
        print("WinDbg + IDA Pro Integration")
        print("="*60 + "\n")

        # Launch IDA first (static analysis)
        print("[1/2] Setting up IDA Pro for static analysis...")
        self.launch_ida()

        print("\n[*] Wait for IDA to finish auto-analysis...")
        print("[*] Press Enter when IDA analysis is complete...")
        input()

        # Attach WinDbg (dynamic debugging)
        print("\n[2/2] Attaching WinDbg for dynamic debugging...")
        self.attach_windbg()

        print("\n" + "="*60)
        print("DEBUGGING WORKFLOW:")
        print("="*60)
        print("""
1. IDA Pro - Static Analysis:
   - Press F5 to see pseudocode of any function
   - Navigate to functions of interest
   - Note down addresses you want to break at
   - Use cross-references (X) to find callers/callees

2. WinDbg - Dynamic Debugging:
   - Set breakpoints: bp <address>
   - Continue execution: g
   - Step through: p (step over), t (trace into)
   - View call stack: k
   - Dump memory: db <address>
   - View registers: r

3. Synchronized Workflow:
   a) Find interesting function in IDA (e.g., VM instruction handler)
   b) Copy address from IDA
   c) Set breakpoint in WinDbg: bp vmware-vmx+<offset>
   d) Trigger the code path in the VM
   e) When WinDbg breaks, analyze runtime state
   f) Correlate with IDA pseudocode to understand behavior

4. Advanced Tips:
   - Use WinDbg scripting to automate analysis
   - Export types from IDA and import to WinDbg
   - Use IDA's remote debugging for kernel-level analysis
   - Enable symbol server in WinDbg for better analysis
        """)
        print("="*60)


def main():
    parser = argparse.ArgumentParser(
        description='Set up WinDbg + IDA debugging for vmware-vmx'
    )
    parser.add_argument(
        '--pid',
        type=int,
        help='PID of vmware-vmx process to attach to'
    )
    parser.add_argument(
        '--ida-path',
        help='Path to IDA Pro executable'
    )
    parser.add_argument(
        '--windbg-path',
        help='Path to WinDbg executable'
    )
    parser.add_argument(
        '--windbg-only',
        action='store_true',
        help='Only attach WinDbg (skip IDA)'
    )
    parser.add_argument(
        '--ida-only',
        action='store_true',
        help='Only launch IDA (skip WinDbg)'
    )

    args = parser.parse_args()

    debugger = VMwareDebugger(
        pid=args.pid,
        ida_path=args.ida_path,
        windbg_path=args.windbg_path
    )

    if args.windbg_only:
        debugger.attach_windbg()
    elif args.ida_only:
        debugger.launch_ida()
    else:
        debugger.setup_synchronized_debugging()


if __name__ == '__main__':
    main()
