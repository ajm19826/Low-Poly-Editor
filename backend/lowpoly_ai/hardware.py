import ctypes
import os
import shutil
import time
from pathlib import Path


def system_profile() -> dict:
    memory_bytes = 0
    if os.name == 'nt':
        class MemoryStatus(ctypes.Structure):
            _fields_ = [
                ('length', ctypes.c_ulong),
                ('memory_load', ctypes.c_ulong),
                ('total_phys', ctypes.c_ulonglong),
                ('avail_phys', ctypes.c_ulonglong),
                ('total_page_file', ctypes.c_ulonglong),
                ('avail_page_file', ctypes.c_ulonglong),
                ('total_virtual', ctypes.c_ulonglong),
                ('avail_virtual', ctypes.c_ulonglong),
                ('avail_extended_virtual', ctypes.c_ulonglong),
            ]
        status = MemoryStatus()
        status.length = ctypes.sizeof(status)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
        memory_bytes = int(status.total_phys)
        memory_load = int(status.memory_load)
    else:
        memory_load = 0
        try:
            pagesize = os.sysconf('SC_PAGE_SIZE')
            total_pages = os.sysconf('PHYS_PAGES')
            memory_bytes = int(pagesize * total_pages)
        except (AttributeError, ValueError):
            memory_bytes = 0

    disk = shutil.disk_usage(str(Path(__file__).resolve().parents[2]))
    target_profile = {
        'name': 'OptiPlex 9020 target profile',
        'estimated_ram_gb': 8,
        'gpu': 'integrated graphics only',
        'cpu': '3rd/4th generation Intel',
        'storage': 'SATA SSD or HDD',
        'quality_mode': '1080p30',
        'concurrency': 1,
    }
    return {
        'os': os.name,
        'cpu_logical_count': os.cpu_count() or 1,
        'total_ram_bytes': memory_bytes,
        'total_ram_gb': round(memory_bytes / (1024 ** 3), 2) if memory_bytes else None,
        'memory_load_percent': memory_load,
        'disk_free_gb': round(disk.free / (1024 ** 3), 2),
        'target_profile': target_profile,
    }


def benchmark_disk(root: Path) -> dict:
    root.mkdir(parents=True, exist_ok=True)
    test_file = root / '.lowpoly-ai-benchmark.tmp'
    payload = b'0' * (1024 * 1024)
    start = time.perf_counter()
    with test_file.open('wb') as output:
        for _ in range(16):
            output.write(payload)
        output.flush()
        os.fsync(output.fileno())
    elapsed = time.perf_counter() - start
    test_file.unlink(missing_ok=True)
    return {
        'bytes_written': 16 * 1024 * 1024,
        'elapsed_seconds': round(elapsed, 3),
        'throughput_mbps': round((16 / elapsed), 2) if elapsed else 0.0,
        'method': '16 MiB sequential local write',
    }


def process_memory_profile() -> dict:
    peak_bytes = 0
    if os.name == 'nt':
        try:
            import ctypes.wintypes
            class ProcessMemoryCounters(ctypes.Structure):
                _fields_ = [
                    ('cb', ctypes.c_ulong),
                    ('page_fault_count', ctypes.c_ulong),
                    ('peak_working_set_size', ctypes.c_size_t),
                    ('working_set_size', ctypes.c_size_t),
                    ('quota_peak_paged_pool_usage', ctypes.c_size_t),
                    ('quota_paged_pool_usage', ctypes.c_size_t),
                    ('quota_peak_non_paged_pool_usage', ctypes.c_size_t),
                    ('quota_non_paged_pool_usage', ctypes.c_size_t),
                    ('pagefile_usage', ctypes.c_size_t),
                    ('peak_pagefile_usage', ctypes.c_size_t),
                ]
            counters = ProcessMemoryCounters()
            counters.cb = ctypes.sizeof(counters)
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [
                ctypes.c_void_p,
                ctypes.POINTER(ProcessMemoryCounters),
                ctypes.c_ulong,
            ]
            ctypes.windll.psapi.GetProcessMemoryInfo.restype = ctypes.c_int
            if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                peak_bytes = int(counters.peak_working_set_size)
        except Exception:
            peak_bytes = 0
    else:
        try:
            import resource
            peak_bytes = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)
        except Exception:
            peak_bytes = 0
    return {
        'peak_working_set_bytes': peak_bytes,
        'peak_working_set_mb': round(peak_bytes / (1024 ** 2), 2),
        'method': 'Windows PeakWorkingSetSize or Unix ru_maxrss',
    }
