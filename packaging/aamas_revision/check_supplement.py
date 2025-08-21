"""Validate the anonymous allowlist, exact copied evidence and compiled supplement."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import zipfile

import pandas as pd
import pymupdf as fitz

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'supplement'
EXPECTED='2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154'

def sha(p):
    with open(p,'rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()

def main():
    record=json.loads((HERE/'supplement_build_receipt.json').read_text())
    assert sha(ROOT/'results/baf_corrected/submission_evidence_manifest.json')==EXPECTED
    assert sha(ROOT/'AAMAS-manuscript.tex')==record['main_sha256']
    archive=HERE/'FairDefer_anonymous_supplement.zip'
    assert sha(archive)==record['zip_sha256'] and archive.stat().st_size<25_000_000
    allowed=set(record['explicit_allowlist'])
    inventory=json.loads((OUT/'CONTENTS_SHA256.json').read_text())
    assert set(inventory)==allowed-{'CONTENTS_SHA256.json'}
    assert {str(p.relative_to(OUT)) for p in OUT.rglob('*') if p.is_file()}==allowed
    forbidden=re.compile(r'University\s+of|Warwick|kumar2_m|/mnt/|/home/|/tmp/|/root/|(?<![A-Za-z])[A-Za-z]:[/\\]|file://|localhost|github\.com|gitlab\.com|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',re.I)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist())==len(allowed) and set(z.namelist())==allowed
        for item in z.infolist():
            assert not item.filename.startswith('/') and '..' not in Path(item.filename).parts
            assert item.external_attr>>16 & 0o170000==0o100000
            assert z.read(item)==(OUT/item.filename).read_bytes()
            if item.filename!='CONTENTS_SHA256.json': assert sha(OUT/item.filename)==inventory[item.filename]
            if item.filename.endswith('.pdf'):
                d=fitz.open(stream=z.read(item),filetype='pdf')
                scan='\n'.join(p.get_text() for p in d)+json.dumps(d.metadata)+d.get_xml_metadata()
                scan+='\n'.join(str(a) for p in d for a in p.get_links())
                assert not d.metadata.get('author') and d.embfile_count()==0
            else: scan=z.read(item).decode('utf8')
            assert not forbidden.search(scan),(item.filename,forbidden.search(scan).group())
    spec=importlib.util.spec_from_file_location('supp_generator',HERE/'make_supplement.py')
    generator=importlib.util.module_from_spec(spec); spec.loader.exec_module(generator)
    frames={name:pd.read_csv(OUT/'data'/f'{name}.csv') for name in (*generator.CSV_NAMES,'expert_heterogeneity','expert_pool_summary',*generator.POSTHOC_NAMES)}
    for name,generated in generator.make_tables(frames).items():
        assert (OUT/'tables'/f'{name}.tex').read_text()==generated,name
    # Compare every copied cell, retaining missing strings and precision.
    source_by_name={Path(x['source']).stem:ROOT/x['source'] for x in record['source_inputs']}
    source_by_name['eo_batches']=ROOT/'results/baf_corrected/submission/figures/eo_scatter_source.csv'
    for copy in record['sanitized_copies']:
        name=Path(copy['target']).stem
        source=source_by_name[name]
        a=pd.read_csv(source,dtype=str,keep_default_na=False)[copy['columns']]
        b=pd.read_csv(OUT/copy['target'],dtype=str,keep_default_na=False)
        pd.testing.assert_frame_equal(a,b)
    assert len(frames['trials'])==3650
    assert len(frames['unavailable_trials'])==5
    assert int((~frames['trials'].complete).sum())==5
    assert set(frames['trials'].experiment)=={'main','ablation','groups','capacities','scalability'}
    assert int(frames['eo_correlations'].n.sum())==10216
    assert int(frames['eo_correlations'].excluded_batches.sum())==264
    fd=frames['eo_correlations'][frames['eo_correlations'].method.str.startswith('FairDefer')]
    assert int(fd.n.sum())==2554
    main_source=(ROOT/'AAMAS-manuscript.tex').read_text()
    promises=[dict(line=i,text=line.strip()) for i,line in enumerate(main_source.splitlines(),1)
              if re.search(r'supplement|appendix',line,re.I)]
    assert len(promises)>=2
    body=(OUT/'supplement.tex').read_text()
    assert r'\label{supp:f3}' in body and r'C_{\rm ref}=1' in body
    assert r'\input{tables/main.tex}' in body and r'\input{tables/paired.tex}' in body
    for promise in promises:
        promise['fulfilled_by']=('Section 1.3: exact F3/C_ref/scaling/slack' if promise['line']<400 else
            'Section 3, Tables 1–5: all main metrics, CIs, n and paired differences' if 'AUROC' not in promise['text'] and 'supplement.}' in promise['text'] else
            'Section 9.2: post-hoc HEM-FN/FP diagnostics' if 'AUROC' in promise['text'] else
            'Section 9: post-hoc paired fairness differences')
    log=(HERE/'supplement_build.log').read_text()
    warnings=[line for line in log.splitlines() if re.search(r'Warning:|Overfull|Underfull|Missing character',line)]
    assert not re.search(r'undefined|multiply defined|Overfull|Missing character|Float too large|Too many unprocessed floats',log,re.I),warnings
    pdf=fitz.open(OUT/'supplement.pdf')
    text='\n'.join(p.get_text() for p in pdf)
    assert not re.search(r'\?\?|\[\s*\?\s*\]',text)
    pages=[]
    for i,p in enumerate(pdf):
        spans=[s for b in p.get_text('dict')['blocks'] if 'lines' in b for line in b['lines'] for s in line['spans'] if s['text'].strip()]
        assert all(p.rect.contains(fitz.Rect(s['bbox'])) for s in spans)
        # Inspect against 0.8-inch content margins with one-point optical allowance.
        assert min(s['bbox'][0] for s in spans)>=56.6,(i,'left')
        assert max(s['bbox'][2] for s in spans)<=555.4,(i,'right')
        pages.append(dict(page=i+1,pixel_sha256=hashlib.sha256(p.get_pixmap(matrix=fitz.Matrix(1.3,1.3)).samples).hexdigest()))
        for xref,ext,kind,name,*_ in p.get_fonts(full=True):
            assert pdf.extract_font(xref)[3] or (kind=='Type3' and '/CharProcs' in pdf.xref_object(xref)),name
    result=dict(passed=True,zip_bytes=archive.stat().st_size,zip_sha256=sha(archive),
        pdf_sha256=sha(OUT/'supplement.pdf'),pages=len(pdf),allowlisted_files=len(allowed),
        copied_csv_files=len(record['sanitized_copies']),copied_cell_equality=True,
        deterministic_table_replay=True,anonymity_scan_passed=True,
        manifest_unchanged=True,main_manuscript_matches_receipt=True,
        manuscript_promises=promises,latex_warnings=warnings,rendered_pages=pages,
        ai_disclosure_limitations='Historical exact model versions and complete prompt archive unavailable; explicitly disclosed, retained excerpts included; no information reconstructed.')
    (HERE/'supplement_qa.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='rendered_pages'},indent=2))

if __name__=='__main__': main()
