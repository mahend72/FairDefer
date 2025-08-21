"""Fail-closed checks of the AAMAS migration, without touching the manuscript."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile

HERE=Path(__file__).resolve().parent

def main():
    spec=importlib.util.spec_from_file_location('aamas_check',HERE/'check.py')
    check=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    source=Path('AAMAS-manuscript.tex').read_text()
    mutations={
        'changed_table_value':source.replace('0.9349 \\pm 0.0018','0.9348 \\pm 0.0018',1),
        'duplicate_actual_label':source+'\n\\label{sec:eo_reliability_short}\n',
        'unresolved_citation':source+'\n\\citep{nonexistent_qa_fixture}\n',
        'changed_prose_test_count':source.replace('96,843','96,842'),
    }
    outcomes={}
    with tempfile.TemporaryDirectory(prefix='fairdefer-qa-guards-') as folder:
        for name,changed in mutations.items():
            assert changed!=source,name
            path=Path(folder)/f'{name}.tex'
            path.write_text(changed)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    check.main(path,Path(folder)/f'{name}.json')
            except AssertionError:
                outcomes[name]='rejected'
            else:
                raise AssertionError(f'Checker accepted corruption: {name}')
    (HERE/'checker_guards.json').write_text(json.dumps(outcomes,indent=2)+'\n')
    print(json.dumps(outcomes,indent=2))

if __name__=='__main__': main()
