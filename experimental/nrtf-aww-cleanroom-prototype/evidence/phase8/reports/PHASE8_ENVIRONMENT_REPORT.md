# Phase 8 Environment Report

Both tokenizers were installed in separate clean virtual environments under `evidence/phase8/environment/`.
Runtime dependencies (`numpy`, `torch`) were installed from the default pip index; the exact project wheels were installed with `pip install --no-deps <wheel>`.
## NRTF/AWW clean-room env
- venv: `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww`
- wheel: `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/dist\nrtf_aww_cleanroom_prototype-0.1.0-py3-none-any.whl`
- python: `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe`

| Command (abbrev) | RC | stdout | stderr |
|---|---:|---|---|
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe --version... | 0 | `logs/nrtf_aww_python_version.stdout.txt` | `logs/nrtf_aww_python_version.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe -m pip --version... | 0 | `logs/nrtf_aww_pip_version.stdout.txt` | `logs/nrtf_aww_pip_version.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe -m pip install... | 0 | `logs/nrtf_aww_pip_upgrade.stdout.txt` | `logs/nrtf_aww_pip_upgrade.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe -m pip install... | 0 | `logs/nrtf_aww_install_runtime.stdout.txt` | `logs/nrtf_aww_install_runtime.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe -m pip install... | 0 | `logs/nrtf_aww_install_wheel.stdout.txt` | `logs/nrtf_aww_install_wheel.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe -m pip show... | 0 | `logs/nrtf_aww_pip_show.stdout.txt` | `logs/nrtf_aww_pip_show.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe -m pip check... | 0 | `logs/nrtf_aww_pip_check.stdout.txt` | `logs/nrtf_aww_pip_check.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe -m pip list... | 0 | `logs/nrtf_aww_pip_editable.stdout.txt` | `logs/nrtf_aww_pip_editable.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_nrtf_aww\Scripts\python.exe -c import json,os,sys,importlib;m=importlib.import_module('nrtf_aww_cleanroom');print(json.dumps({'module':m.__name__,'version':getattr(m,'__version__',None),'file':m.__file__,'sys_path':sys.path,'cwd':os.getcwd()}))... | 0 | `logs/nrtf_aww_import_verify.stdout.txt` | `logs/nrtf_aww_import_verify.stderr.txt` |
## RTF frozen env
- venv: `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf`
- wheel: `<workspace>/RTF_NRTF_PHASE7_RTF_IMPLEMENTATION_001\dist_phase8\relational_token_framework-0.2.2rc1-py3-none-any.whl`
- python: `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe`

| Command (abbrev) | RC | stdout | stderr |
|---|---:|---|---|
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe --version... | 0 | `logs/rtf_python_version.stdout.txt` | `logs/rtf_python_version.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe -m pip --version... | 0 | `logs/rtf_pip_version.stdout.txt` | `logs/rtf_pip_version.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe -m pip install... | 0 | `logs/rtf_pip_upgrade.stdout.txt` | `logs/rtf_pip_upgrade.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe -m pip install... | 0 | `logs/rtf_install_runtime.stdout.txt` | `logs/rtf_install_runtime.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe -m pip install... | 0 | `logs/rtf_install_wheel.stdout.txt` | `logs/rtf_install_wheel.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe -m pip show... | 0 | `logs/rtf_pip_show.stdout.txt` | `logs/rtf_pip_show.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe -m pip check... | 0 | `logs/rtf_pip_check.stdout.txt` | `logs/rtf_pip_check.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe -m pip list... | 0 | `logs/rtf_pip_editable.stdout.txt` | `logs/rtf_pip_editable.stderr.txt` |
| <workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\environment\phase8_env_rtf\Scripts\python.exe -c import json,os,sys,importlib;m=importlib.import_module('relational_token_framework');print(json.dumps({'module':m.__name__,'version':getattr(m,'__version__',None),'file':m.__file__,'sys_path':sys.path,'cwd':os.getcwd()}))... | 1 | `logs/rtf_import_verify.stdout.txt` | `logs/rtf_import_verify.stderr.txt` |
