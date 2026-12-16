from __future__ import annotations
import json, os, subprocess, sys, hashlib, shutil, importlib.metadata, platform
from pathlib import Path

base = Path(__file__).resolve().parents[1]
logs = base/'evidence'/'test_logs'
mach = base/'evidence'/'machine'
logs.mkdir(parents=True, exist_ok=True)
mach.mkdir(parents=True, exist_ok=True)

def run(cmd, name, cwd=None, env=None):
    p = subprocess.run(cmd, cwd=cwd or base, env=env, capture_output=True, text=True)
    (logs/f'{name}.stdout.txt').write_text(p.stdout, encoding='utf-8')
    (logs/f'{name}.stderr.txt').write_text(p.stderr, encoding='utf-8')
    return {'name':name,'cmd':cmd,'rc':p.returncode,'stdout':str(logs/f'{name}.stdout.txt'),'stderr':str(logs/f'{name}.stderr.txt')}

results = []
env = os.environ.copy()
env['PYTHONPATH'] = str(base/'src') + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
# pytest
results.append(run([sys.executable,'-m','pytest','-q'], 'pytest', env=env))
# build
build_cmd = [sys.executable,'-m','build']
results.append(run(build_cmd, 'build', env=env))
# packaging checks
dist = base/'dist'
artifacts = sorted(dist.glob('*')) if dist.exists() else []
# clean install in temp venv
import tempfile, venv
tmp = Path(tempfile.mkdtemp(prefix='aww_cleanroom_'))
venv_dir = tmp/'venv'
venv.EnvBuilder(with_pip=True, clear=True).create(venv_dir)
py = venv_dir/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
# install wheel offline if exists
wheels = sorted(dist.glob('*.whl'))
sdists = sorted(dist.glob('*.tar.gz'))
if wheels:
    results.append(run([str(py),'-m','pip','install','--no-index','--no-deps',str(wheels[0])],'pip_install_wheel'))
    results.append(run([str(py),'-c','import nrtf_aww_cleanroom, json; print(nrtf_aww_cleanroom.__version__)'],'import_outside_source'))
# metadata/record checks
pkg_info = {}
if wheels:
    import zipfile
    with zipfile.ZipFile(wheels[0]) as z:
        names = z.namelist()
        pkg_info['wheel_members'] = names
        pkg_info['has_record'] = any(n.endswith('.dist-info/RECORD') for n in names)
        pkg_info['has_metadata'] = any(n.endswith('.dist-info/METADATA') for n in names)
        meta_name = [n for n in names if n.endswith('METADATA')][0]
        meta = z.read(meta_name).decode('utf-8',errors='replace')
        pkg_info['metadata'] = meta
        rec_name = [n for n in names if n.endswith('RECORD')]
        if rec_name:
            rec = z.read(rec_name[0]).decode('utf-8',errors='replace').splitlines()
            pkg_info['record_lines'] = len(rec)
            missing=[]
            for line in rec:
                if not line.strip(): continue
                f = line.rsplit(',',2)[0]
                if f not in names and not f.endswith('.dist-info/RECORD'):
                    missing.append(f)
            pkg_info['record_missing_files'] = missing
(mach/'packaging_info.json').write_text(json.dumps(pkg_info,indent=2),encoding='utf-8')
(mach/'validation_results.json').write_text(json.dumps({'results':results,'platform':platform.platform(),'python':sys.version,'tmp':str(tmp)},indent=2),encoding='utf-8')
print(json.dumps({'results':[{'name':r['name'],'rc':r['rc']} for r in results],'wheel':str(wheels[0]) if wheels else None}))
