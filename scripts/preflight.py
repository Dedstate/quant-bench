#!/usr/bin/env python3
"""Read-only capability diagnostics; no installs, network or model downloads."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

PACKAGES = ('torch', 'transformers', 'accelerate', 'bitsandbytes', 'datasets', 'matplotlib')
ROOT = Path(__file__).resolve().parents[1]


def command(args, timeout=30):
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        return {'returncode': result.returncode, 'stdout': result.stdout.strip(), 'stderr': result.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'returncode': None, 'error': type(exc).__name__}


def package_version(name):
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def torch_probe():
    if package_version('torch') is None:
        return {'cuda_available': None, 'reason': 'torch not installed'}
    code = '''import json, torch
available = torch.cuda.is_available()
print(json.dumps({'cuda_available': available, 'torch_version': torch.__version__, 'cuda_build': torch.version.cuda, 'devices': [{'name': torch.cuda.get_device_name(i), 'capability': list(torch.cuda.get_device_capability(i)), 'total_memory_bytes': torch.cuda.get_device_properties(i).total_memory} for i in range(torch.cuda.device_count())] if available else []}))'''
    result = command([sys.executable, '-c', code], timeout=45)
    if result['returncode'] == 0:
        try:
            data = json.loads(result['stdout'].splitlines()[-1])
            if isinstance(data, dict) and isinstance(data.get('cuda_available'), bool):
                return data
        except (ValueError, IndexError):
            pass
    return {'cuda_available': None, 'reason': 'torch probe failed', 'diagnostic': result}


def collect():
    smi = shutil.which('nvidia-smi')
    return {
        'python': platform.python_version(),
        'platform': platform.system(),
        'architecture': platform.machine(),
        'disk_free_bytes': shutil.disk_usage(ROOT).free,
        'packages': {name: package_version(name) for name in PACKAGES},
        'nvidia_smi': command([smi, '--query-gpu=index,name,memory.total,driver_version', '--format=csv,noheader,nounits']) if smi else {'returncode': None, 'reason': 'not found'},
        'torch_probe': torch_probe(),
        'limitations': 'CUDA visibility only; quantization kernels, network and model fit not tested.'
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-cuda', action='store_true', help='exit 2 unless PyTorch confirms CUDA visibility')
    args = parser.parse_args(argv)
    result = collect()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if args.require_cuda and result['torch_probe']['cuda_available'] is not True else 0


if __name__ == '__main__':
    sys.exit(main())
