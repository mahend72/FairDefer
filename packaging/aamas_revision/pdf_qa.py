"""Final PDF and warning inventory; reads packaging outputs only."""
import hashlib
import json
from pathlib import Path
import re

import pymupdf as fitz

HERE=Path(__file__).resolve().parent
BUILD=HERE/'build/final'

def main():
    path=BUILD/'AAMAS-manuscript.pdf'
    doc=fitz.open(path)
    texts=[p.get_text() for p in doc]
    reference_pages=[i+1 for i,t in enumerate(texts) if re.search(r'^References$',t,re.M)]
    assert len(doc)==9 and reference_pages==[9]
    source=Path('AAMAS-manuscript.tex').read_text()
    active=re.sub(r'(?<!\\)%[^\n]*','',source)
    assert r'\documentclass[sigconf,anonymous]{aamas}' in active
    assert not re.search(r'\\(?:author|affiliation|email)\s*\{',active)
    assert 'Anonymous Author(s)' in texts[0] and not doc.metadata.get('author')
    scan='\n'.join(texts)+json.dumps(doc.metadata)+doc.get_xml_metadata()
    bad=re.findall(r'\?\?|\[\s*\?\s*\]|University of Warwick|kumar2_m|/mnt/|/home/|C:\\Users|file://|localhost',scan,re.I)
    assert not bad,bad
    links=[link.get('uri','') for p in doc for link in p.get_links()]
    assert not any(re.search(r'file:|localhost|/mnt/|/home/',u,re.I) for u in links)
    assert doc.embfile_count()==0
    review=json.loads((HERE/'visual_review.json').read_text())
    rendered={str(i+1):hashlib.sha256(p.get_pixmap(
        matrix=fitz.Matrix(review['render_scale'],review['render_scale'])).samples).hexdigest()
        for i,p in enumerate(doc)}
    assert rendered==review['pixel_sha256'],'PDF appearance changed: fresh visual review required'
    geometry=[]
    for i,p in enumerate(doc):
        spans=[s for b in p.get_text('dict')['blocks'] if 'lines' in b
               for line in b['lines'] for s in line['spans'] if s['text'].strip()]
        assert all(p.rect.contains(fitz.Rect(s['bbox'])) for s in spans)
        geometry.append(dict(page=i+1,text_left=min(s['bbox'][0] for s in spans),
            text_right=max(s['bbox'][2] for s in spans),
            last_text_bottom=max(s['bbox'][3] for s in spans)))
    fonts={}
    for p in doc:
        for xref,ext,kind,name,*_ in p.get_fonts(full=True):
            embedded=bool(doc.extract_font(xref)[3]) or (kind=='Type3' and '/CharProcs' in doc.xref_object(xref))
            assert embedded,name
            fonts[name]=dict(type=kind,embedded=embedded)
    log=(BUILD/'AAMAS-manuscript.log').read_text()
    blg=(BUILD/'AAMAS-manuscript.blg').read_text()
    assert not re.search(r'Overfull \\hbox|undefined|multiply defined|Missing character|Float too large|Too many unprocessed floats',log,re.I)
    warnings=[]
    for i,line in enumerate(log.splitlines(),1):
        if re.search(r'Underfull|Overfull|Warning:',line):
            if 'CCS concepts' in line:
                reason='Inherited ACM-class advisory; the official AAMAS kit sample has no CCS block and the AAMAS instructions do not require one. No class warning suppressed.'
            elif 'Overfull' in line:
                assert 'vbox (1.541pt' in line,line
                reason='Internal final-reference column balancing; inspected PDF has no page-edge overflow or clipping. No layout parameter changed.'
            else:
                reason='Stretch/justification diagnostic; all affected pages and bibliography visually checked. No overlap or clipping.'
            warnings.append(dict(source='AAMAS-manuscript.log',line=i,message=line,
                                 classification='harmless',reason=reason))
    for i,line in enumerate(blg.splitlines(),1):
        if line.startswith('Warning--'):
            optional_pages='page numbers missing' in line and 'pearson2026' not in line
            warnings.append(dict(source='AAMAS-manuscript.blg',line=i,message=line,
                classification='should fix' if optional_pages else 'harmless',
                reason=('Optional page metadata remains unverified; title, authors, venue, year and primary URL render. Not a missing citation.'
                        if optional_pages else 'Optional publisher address omitted, or volume/page fields inapplicable to the linked TMLR article. No metadata invented.')))
    result=dict(pdf_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        source_sha256=hashlib.sha256(Path('AAMAS-manuscript.tex').read_bytes()).hexdigest(),
        main_text_pages=8,total_pages=len(doc),references_start_page=9,
        automated_anonymity_passed=True,metadata=doc.metadata,
        visually_reviewed_pages_unchanged=True,
        embedded_fonts=fonts,page_geometry=geometry,
        unresolved_citations_or_references=0,overfull_horizontal_boxes=0,
        warnings=warnings,
        manual_review='All nine rendered pages inspected by the assistant; final-build render identity checked separately. Table 1 is compact but readable; Table 2 and all six EO panels are readable. No overlap/clipping. Extra whitespace on page 8 is the unforced content remainder before the requested reference-page break.',
        scope_limitation='This check covers the main PDF. The anonymous supplementary package is checked separately in supplement_qa.json and supplement_visual_review.md; both main-paper promises are fulfilled there.')
    (HERE/'final_pdf_qa.json').write_text(json.dumps(result,indent=2)+'\n')
    rows=['# Final AAMAS warning inventory','','No blocking TeX warnings. No warning was suppressed.',
          '','| File:line | Warning | Classification | Assessment |','|---|---|---|---|']
    rows.extend(f"| {w['source']}:{w['line']} | `{w['message']}` | {w['classification']} | {w['reason']} |" for w in warnings)
    rows.extend(['','Tectonic also prints font-request diagnostics prefixed `warning:`. These are font-loading traces, not missing-font warnings; every PDF font is embedded. The full console output is retained in `build/final/build_output.txt`.'])
    (HERE/'warning_inventory.md').write_text('\n'.join(rows)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['warnings','embedded_fonts','metadata','page_geometry']},indent=2))

if __name__=='__main__': main()
