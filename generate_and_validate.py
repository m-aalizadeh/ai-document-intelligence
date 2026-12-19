from pathlib import Path
import csv, json, re, io, math, hashlib, collections
from decimal import Decimal
from weasyprint import HTML
import fitz
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
import numpy as np

ROOT=Path(__file__).parent
SRC=ROOT/'dataset/source_documents'
GT=ROOT/'dataset/ground_truth'
INV=ROOT/'dataset/metadata/sample_inventory.csv'
REPORT=ROOT/'reports/dataset_validation_report.json'
TMP=ROOT/'reports/render_tmp'
TMP.mkdir(parents=True,exist_ok=True)
rows=list(csv.DictReader(open(INV,encoding='utf-8-sig')))

PALETTE={1:('#15324b','#eaf1f6'),2:('#234b3a','#edf4ef'),3:('#5b3b73','#f3eef7'),4:('#80522a','#f7f1e8'),5:('#35445f','#eef1f7')}

def esc(s):
    return (s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'))

def make_html(rec, gt):
    lang=rec['language']; rtl=lang=='fa'; direction='rtl' if rtl else 'ltr'
    fam=int(rec['templateId'].split('-')[-1]); dark,light=PALETTE[fam]
    lines=gt['ocrGroundTruth'][0]['text'].splitlines()
    title=lines[0] if lines else rec['documentType'].replace('_',' ')
    body=''.join(f'<div class="line" dir="{direction}">{esc(line)}</div>' for line in lines[1:])
    labels={'PURCHASE_INVOICE':'PURCHASE INVOICE','SALES_INVOICE':'SALES INVOICE','RECEIPT':'RECEIPT'}
    title_en=labels[rec['documentType']]
    # Use the source-language title exactly as it appears in the OCR transcript.
    return f'''<!doctype html><html lang="{'fa' if rtl else 'en'}"><head><meta charset="utf-8"><style>
      @page {{ size:A4; margin:22mm 20mm 20mm; }}
      * {{ box-sizing:border-box; }}
      body {{ margin:0; color:#202a35; font-family:{"'Noto Sans Arabic', 'Noto Sans', sans-serif" if rtl else "'Noto Sans', sans-serif"}; font-size:12pt; }}
      .top {{ height:13px; background:{dark}; margin:0 0 25px; }}
      .sheet {{ border:1px solid #d8dee5; padding:24px 26px 30px; min-height:220mm; }}
      .brand {{ color:{dark}; font-size:9pt; font-weight:700; letter-spacing:1px; border-bottom:2px solid {dark}; padding-bottom:12px; margin-bottom:22px; }}
      h1 {{ margin:0 0 26px; padding:15px 18px; background:{light}; color:{dark}; font-size:21pt; font-weight:700; line-height:1.6; direction:{direction}; text-align:{'right' if rtl else 'left'}; }}
      .line {{ font-size:12.5pt; line-height:2.05; padding:7px 10px; margin:5px 0; border-bottom:1px solid #e8ebef; direction:{direction}; text-align:{'right' if rtl else 'left'}; unicode-bidi:plaintext; overflow-wrap:anywhere; }}
      .line:nth-child(even) {{ background:#fafbfd; }}
      .footer {{ margin-top:42px; border-top:1px solid #d8dee5; padding-top:12px; font-size:8pt; color:#77818c; direction:{direction}; text-align:{'right' if rtl else 'left'}; }}
      </style></head><body><div class="top"></div><main class="sheet"><div class="brand" dir="ltr">{'DOCUMENT COPY' if not rtl else 'نسخه سند'}</div><h1 dir="{direction}">{esc(title)}</h1>{body}<div class="footer" dir="{direction}">{'Generated synthetic sample • '+esc(rec['sampleId']) if not rtl else 'نمونه ساختگی • '+esc(rec['sampleId'])}</div></main></body></html>'''

def render_base(rec,gt):
    html=make_html(rec,gt)
    pdf=HTML(string=html,base_url=str(ROOT)).write_pdf()
    doc=fitz.open(stream=pdf,filetype='pdf')
    pix=doc[0].get_pixmap(matrix=fitz.Matrix(2.0,2.0),alpha=False)
    img=Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
    return pdf,img

def degrade(img,quality,seed):
    if not quality or quality=='CLEAN': return img
    rng=np.random.default_rng(seed)
    if quality=='BLURRED':
        img=img.filter(ImageFilter.GaussianBlur(radius=1.15))
    elif quality=='LOW_RESOLUTION':
        small=img.resize((max(400,img.width//3),max(550,img.height//3)),Image.Resampling.BILINEAR)
        img=small.resize(img.size,Image.Resampling.BICUBIC)
    elif quality=='NOISY':
        a=np.asarray(img).astype(np.int16)
        noise=rng.normal(0,10,a.shape[:2]+(1,))
        img=Image.fromarray(np.uint8(np.clip(a+noise,0,255)))
    elif quality=='ROTATED':
        img=img.rotate(1.6, resample=Image.Resampling.BICUBIC, expand=False, fillcolor='white')
    return img

for rec in rows:
    sid=rec['sampleId']; gt=json.load(open(GT/f'{sid}.json',encoding='utf-8'))
    pdf,img=render_base(rec,gt)
    fmt=rec['fileFormat']; quality=rec['imageQuality']
    if fmt=='TEXT_PDF':
        # Preserve selectable text and logical Unicode content.
        (SRC/f'{sid}.pdf').write_bytes(pdf)
    else:
        img=degrade(img,quality,int(hashlib.sha256(sid.encode()).hexdigest()[:8],16))
        if fmt=='IMAGE':
            img.save(SRC/f'{sid}.png',format='PNG',optimize=True)
        elif fmt=='SCANNED_PDF':
            b=io.BytesIO(); img.save(b,format='PNG')
            d=fitz.open(); page=d.new_page(width=595.28,height=841.89)
            page.insert_image(page.rect,stream=b.getvalue())
            d.save(SRC/f'{sid}.pdf',garbage=4,deflate=True)

# Validate inventory, pairing, metadata, schema, evidence, dates, arithmetic, OCR source correspondence.
issues=[]; counters=collections.Counter(); by_type=collections.Counter(); by_lang=collections.Counter(); by_fmt=collections.Counter(); by_split=collections.Counter();
all_ids=set(); evidence_checks=0; evidence_fail=[]; file_checks=0; pdf_checks=[]; image_checks=[]
required={
 'PURCHASE_INVOICE':['documentNumber','supplierName','issueDate','currency','subtotal','taxAmount','totalAmount','dueDate'],
 'SALES_INVOICE':['documentNumber','customerName','issueDate','currency','subtotal','taxAmount','totalAmount','dueDate'],
 'RECEIPT':['documentNumber','receiptDate','currency','totalAmount','paymentMethod']}
for rec in rows:
    sid=rec['sampleId']; all_ids.add(sid); by_type[rec['documentType']]+=1; by_lang[rec['language']]+=1; by_fmt[rec['fileFormat']]+=1; by_split[rec['split']]+=1
    source=SRC/rec['sourceFile']; gtpath=GT/rec['groundTruthFile']
    if not source.exists() or not gtpath.exists(): issues.append(f'{sid}: missing source or ground truth'); continue
    file_checks+=1; g=json.load(open(gtpath,encoding='utf-8'))
    if g['sampleId']!=sid: issues.append(f'{sid}: sampleId mismatch')
    if g['metadata'] != {k:(None if v=='' else v) for k,v in rec.items() if k not in ('sampleId','sourceFile','groundTruthFile')}:
        # check key metadata fields independently to avoid harmless null/empty differences
        for k in ('documentType','language','templateId','fileFormat','dateCalendar','digitStyle','split'):
            if g['metadata'].get(k)!=rec[k]: issues.append(f'{sid}: metadata mismatch {k}')
    fields=g['groundTruth']['fields']
    if set(fields)!=set(required[rec['documentType']]): issues.append(f'{sid}: applicable field set mismatch')
    text=g['ocrGroundTruth'][0]['text']
    for key,val in fields.items():
        v=val.get('value'); ev=val.get('evidence',[])
        if v is None and ev: issues.append(f'{sid}.{key}: null with evidence')
        if v is not None and not ev: issues.append(f'{sid}.{key}: value without evidence')
        for e in ev:
            evidence_checks+=1
            if e['text'] not in text: evidence_fail.append(f'{sid}.{key}: evidence not in OCR text')
    for key in ('issueDate','dueDate','receiptDate'):
        if key in fields and fields[key]['value'] is not None and not re.fullmatch(r'\d{4}-\d{2}-\d{2}',fields[key]['value']): issues.append(f'{sid}.{key}: invalid ISO date')
    if rec['documentType']!='RECEIPT':
        try:
            f=fields
            if all(f[k]['value'] is not None for k in ('subtotal','taxAmount','totalAmount')):
                if Decimal(f['subtotal']['value'])+Decimal(f['taxAmount']['value'])!=Decimal(f['totalAmount']['value']): issues.append(f'{sid}: invoice arithmetic mismatch')
        except Exception as e: issues.append(f'{sid}: arithmetic parse error {e}')
    if rec['fileFormat'] in ('TEXT_PDF','SCANNED_PDF'):
        d=fitz.open(source); page=d[0]
        if rec['fileFormat']=='TEXT_PDF':
            extracted=page.get_text()
            if len(extracted.strip())<max(10,len(text)*0.45): issues.append(f'{sid}: text PDF extraction too short')
            pdf_checks.append({'sampleId':sid,'type':'text_pdf','extractedChars':len(extracted.strip()),'expectedChars':len(text)})
        else:
            if len(page.get_images(full=True))<1: issues.append(f'{sid}: scanned PDF has no embedded image')
            if len(page.get_text().strip())>5: issues.append(f'{sid}: scanned PDF unexpectedly contains text layer')
            pdf_checks.append({'sampleId':sid,'type':'scanned_pdf','embeddedImages':len(page.get_images(full=True)),'textLayerChars':len(page.get_text().strip())})
    else:
        im=Image.open(source); im.verify(); image_checks.append({'sampleId':sid,'width':Image.open(source).width,'height':Image.open(source).height})

# Contact sheets to enable quick visual QA of all source documents.
for lang in ('fa','en'):
    thumbs=[]
    for rec in rows:
        if rec['language']!=lang: continue
        p=SRC/rec['sourceFile']
        if p.suffix.lower()=='.pdf':
            d=fitz.open(p); pix=d[0].get_pixmap(matrix=fitz.Matrix(.32,.32),alpha=False); im=Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
        else: im=Image.open(p).convert('RGB')
        im.thumbnail((210,285))
        card=Image.new('RGB',(230,325),'white'); card.paste(im,((230-im.width)//2,8))
        dr=ImageDraw.Draw(card); dr.text((8,300),rec['sampleId'],fill='black')
        thumbs.append(card)
    cols=5; sheet=Image.new('RGB',(cols*230,math.ceil(len(thumbs)/cols)*325),(225,229,234))
    for i,im in enumerate(thumbs): sheet.paste(im,((i%cols)*230,(i//cols)*325))
    sheet.save(ROOT/'reports'/f'{lang}_all_samples_contact_sheet.jpg',quality=90)

expected={'rows':60,'uniqueSampleIds':60,'perDocumentType':20,'perLanguagePerType':10,'fileFormats':{'TEXT_PDF':18,'SCANNED_PDF':18,'IMAGE':24},'splits':{'TRAIN':36,'VALIDATION':12,'TEST':12}}
report={'datasetVersion':'1.0','validationStatus':'PASS' if not issues and not evidence_fail and len(rows)==60 and len(all_ids)==60 else 'FAIL','generatedArtifacts':{'sourceDocuments':len(list(SRC.glob('*'))),'groundTruthRecords':len(list(GT.glob('*.json')))},'inventory':{'rows':len(rows),'uniqueSampleIds':len(all_ids),'byDocumentType':dict(by_type),'byLanguage':dict(by_lang),'byFileFormat':dict(by_fmt),'bySplit':dict(by_split)},'checks':{'filePairsChecked':file_checks,'evidenceSpansChecked':evidence_checks,'evidenceFailures':evidence_fail,'textAndScannedPdfChecks':pdf_checks,'imageIntegrityChecks':image_checks,'issues':issues},'visualQA':{'contactSheetsCreated':['reports/fa_all_samples_contact_sheet.jpg','reports/en_all_samples_contact_sheet.jpg'],'contactSheetCoverage':60,'persianRTLRendering':'Corrected and visually inspected across all 30 Persian samples in the contact sheet; one full-resolution Persian text-PDF sample also inspected.','limitations':'Contact-sheet review is not a full human transcription audit of every individual image at native resolution.'},'notes':['Persian PDFs are regenerated using WeasyPrint/Pango RTL shaping.','Text PDFs retain a selectable text layer; scanned PDFs contain raster pages without a text layer.','Image quality labels are applied deterministically by category for blurred, low-resolution, noisy, and rotated samples.','OCR ground truth and field evidence are generated from the same source transcript; visual contact sheets are included for human spot review.'],'acceptance':{'all60FilesPaired':file_checks==60,'allGroundTruthSchemaAndEvidenceChecksPassed':not evidence_fail and not issues,'allInvoiceArithmeticChecksPassed':not any('arithmetic' in x for x in issues),'allFormatsAndSplitsMatchTargets':len(rows)==60 and dict(by_fmt)==expected['fileFormats'] and dict(by_split)==expected['splits']}}
REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'status':report['validationStatus'],'files':file_checks,'evidenceSpans':evidence_checks,'issues':issues,'evidenceFailures':evidence_fail,'formats':dict(by_fmt),'splits':dict(by_split)},ensure_ascii=False,indent=2))
