"""校验编号、引用、状态、原件路径、阅读链接及派生索引。"""
from pathlib import Path
from collections import Counter
import json,re
import yaml
from reading_folder import check_reading_folder

ROOT=Path(__file__).resolve().parents[1]
def read(p):return yaml.safe_load(p.read_text(encoding='utf-8'))
def require(ok,message):
    if not ok:raise ValueError(message)
def check_file(path):
    p=Path(path)
    require(not p.is_absolute() and '..' not in p.parts and not re.match(r'^[A-Za-z]:',path),f'不是仓库相对路径: {path}')
    require((ROOT/p).is_file(),f'缺少文件: {path}')
def main():
    records={};referenced=Counter()
    allowed={'original':{'available','partial','missing'},'completeness':{'unverified','verified','partial'},'translation':{'missing','partial','available','complete'},'review':{'inherited','partial','ai_revised','not_compared','human_reviewed'}}
    for p in sorted((ROOT/'records').glob('*/metadata.yaml')):
        r=read(p);rid=r['id'];require(rid==p.parent.name and re.fullmatch(r'WRI-\d{4}',rid),f'编号不匹配: {p}')
        require(rid not in records,f'重复编号: {rid}');records[rid]=r
        for key in ['title_original','title_zh','type','published_at','source_language','participants','sources','raw_files','translation','status','notes']:require(key in r,f'{rid} 缺字段 {key}')
        for key,values in allowed.items():require(r['status'][key] in values,f'{rid} 非法状态 {key}')
        if r['status']['original']!='missing':require((p.parent/f"source.{r['source_language']}.md").is_file(),f'{rid} 缺原文文件')
        if r['status']['translation']!='missing':require((p.parent/'translation.zh-Hans.md').is_file(),f'{rid} 缺译文文件')
        for raw in r['raw_files']:
            check_file(raw['file'])
            if raw['role']=='web_snapshot':require(Path(raw['file']).suffix.lower() in ('.html','.htm','.mhtml'),f'{rid} 网页快照类型与文件不符')
        require('sha256' not in r and 'processing' not in r,f'{rid} 含已取消字段')
    for kind,idkey in [('publications','publication_id'),('web','web_id')]:
        for p in sorted((ROOT/kind).glob('*/contents.yaml')):
            c=read(p);require(c[idkey]==p.parent.name,f'来源编号不一致: {p}')
            require(read(p.with_name('metadata.yaml'))['id']==c[idkey],f'元数据编号不一致: {p}')
            seen=set()
            for x in c['items']:
                rid=x['record_id'];require(rid in records,f'无效篇目引用 {rid}');require(rid not in seen,f'来源内重复引用 {rid}');seen.add(rid);referenced[rid]+=1
            for rid in c.get('related_web_records',[]):require(rid in records,f'无效相关记录 {rid}')
    require(set(referenced)==set(records),'存在未归属任何来源的正文')
    for x in read(ROOT/'research/leads.yaml')['leads']:
        for f in x['evidence_files']:check_file(f['file'])
        if x.get('participants_hint'):
            h=x['participants_hint'];check_file(h['source_file'])
            require(h['status']=='unverified','旧清单人物线索不得视为已核实名单')
            groups=json.loads((ROOT/h['source_file']).read_text(encoding='utf-8-sig'))
            g=next((g for g in groups if g['组号']==h['source_group']),None)
            require(g is not None and g['受访者']==h['text'],f'人物线索与历史清单不一致: {x["id"]}')
    indexed=[json.loads(s) for s in (ROOT/'catalog/records.jsonl').read_text(encoding='utf-8').splitlines()]
    require({r['id'] for r in indexed}==set(records),'派生索引编号不一致')
    for r in indexed:
        require({k:v for k,v in r.items() if k not in ('memberships','path')}==records[r['id']],f'索引过期: {r["id"]}')
    check_reading_folder(ROOT, indexed)
    for p in [ROOT/'README.md',*list((ROOT/'catalog').glob('*.md'))]:
        for dest in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if dest.startswith(('http:','https:','#')):continue
            require((p.parent/dest.split('#')[0]).exists(),f'断链: {p.name} -> {dest}')
    print(f'Validation passed: {len(records)} records; references, states, files, links and indexes consistent.')
if __name__=='__main__':main()
