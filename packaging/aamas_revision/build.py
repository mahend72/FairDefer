"""Package-only AAMAS build, with verified official assets and isolated aux files."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
ASSETS={
    'aamas.cls':'e88c8e3e5fd1e39f93a2a4fa5b664e125b67487996b4236668206acf5c70ca7e',
    'ACM-Reference-Format.bst':'8ec002c927068bfc5b3cfe71b66aa4767b9e485530ac3c67ba5c064df4c2e6ac',
}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--kit',type=Path,required=True,help='Extracted official AAMAS 2027 kit')
    parser.add_argument('--tectonic',default='tectonic')
    args=parser.parse_args()
    for name,expected in ASSETS.items():
        assert hashlib.sha256((args.kit/name).read_bytes()).hexdigest()==expected,name
    destination=HERE/'build/final'
    destination.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='fairdefer-final-build-') as temp:
        staging=Path(temp)
        for name in [*ASSETS,'by.pdf']:
            shutil.copy2(args.kit/name,staging/name)
        for name in ['AAMAS-manuscript.tex','aamas_refs.bib']:
            shutil.copy2(ROOT/name,staging/name)
        (staging/'packaging').symlink_to(ROOT/'packaging',target_is_directory=True)
        result=subprocess.run([args.tectonic,'-c','minimal','--untrusted','--only-cached',
            '--keep-logs','--keep-intermediates',str(staging/'AAMAS-manuscript.tex')],
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        (destination/'build_output.txt').write_text(result.stdout)
        for suffix in ['pdf','log','blg','bbl','aux','out']:
            path=staging/f'AAMAS-manuscript.{suffix}'
            if path.exists(): shutil.copy2(path,destination/path.name)
        assert result.returncode==0,result.stdout[-3000:]
        print(destination/'AAMAS-manuscript.pdf')

if __name__=='__main__': main()
