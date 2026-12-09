"""从唯一维护的元数据生成阅读索引；在仓库任意位置执行均可。"""
from pathlib import Path
from collections import defaultdict
import csv,json
import yaml
from reading_folder import update_reading_folder

ROOT=Path(__file__).resolve().parents[1]
def read(p):return yaml.safe_load(p.read_text(encoding='utf-8'))
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s.rstrip()+'\n',encoding='utf-8',newline='\n')
def link(r):
    rid=r['id'];return f"[{rid} {r['title_zh']}](../records/{rid}/translation.zh-Hans.md)"
def main():
    records={read(p)['id']:read(p) for p in sorted((ROOT/'records').glob('*/metadata.yaml'))}
    memberships=defaultdict(list);lines=['# 阅读索引','','此文件自动生成。按来源归并，多人对谈与网页分页不拆分。',''];by_person=defaultdict(list)
    for kind,label in [('publications','纸本／电子刊物'),('web','网络媒体')]:
        lines += ['## '+label,'']
        for p in sorted((ROOT/kind).glob('*/metadata.yaml')):
            m=read(p);c=read(p.with_name('contents.yaml'));name=m.get('title_zh',m.get('name'))
            lines += [f"### [{m['id']} {name}](../{kind}/{m['id']}/metadata.yaml)",'']
            if not c['items']:lines += ['尚无已收录正文；见缺漏索引。','']
            for item in c['items']:
                r=records[item['record_id']];memberships[r['id']].append({'id':m['id'],'name':name,'kind':kind})
                lines += [f"- {link(r)} — 原文：{r['status']['original']}；校订：{r['status']['review']}"]
            lines += ['']
            if c.get('related_web_records'):
                lines += ['相关网刊（尚未确认与纸本内容等同）：','']+[f'- {link(records[rid])}' for rid in c['related_web_records']]+['']
    rows=[]
    for rid,r in records.items():
        people=[p['name'] for p in r['participants']]
        for name in people:by_person[name].append(r)
        rows.append({**r,'memberships':memberships[rid],'path':f'records/{rid}'})
    write(ROOT/'catalog/阅读索引.md','\n'.join(lines))
    lines=['# 参与者索引','','此文件自动生成；名单只收录已明确登记的人物，尚非全部出席者名册。','']
    for name,rr in sorted(by_person.items()):lines += ['## '+name,'']+['- '+link(r) for r in rr]+['']
    write(ROOT/'catalog/参与者索引.md','\n'.join(lines))
    lines=['# 缺漏与复核索引','','这是现有清单的缺口，不代表已穷尽所有可能材料。','', '## 待补来源线索','']
    for x in read(ROOT/'research/leads.yaml')['leads']:
        lines += [f"### {x['id']} {x['title']}",'',x['next_step'],'']+[f'- [来源]({url})' for url in x['source_urls']]+['']
        if x.get('participants_hint'):
            h=x['participants_hint']
            lines += [f"旧清单人物线索（待核）：{h['text']}",'',f"依据：[历史清单 {h['source_group']}](../{h['source_file']})。{h['note']}",'']
    lines += ['## 正文记录的校订状态','','| 编号及标题 | 原文 | 完整性 | 译文 | 校订 |','|---|---|---|---|---|']
    for r in records.values():
        s=r['status'];lines += [f"| {link(r)} | {s['original']} | {s['completeness']} | {s['translation']} | {s['review']} |"]
    write(ROOT/'catalog/缺漏索引.md','\n'.join(lines)+'\n')
    write(ROOT/'catalog/records.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
    with (ROOT/'catalog/records.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f, lineterminator='\n');w.writerow(['id','title','type','participants','source','original','translation','review','path'])
        for r in rows:w.writerow([r['id'],r['title_zh'],r['type'],'、'.join(p['name'] for p in r['participants']),'；'.join(x['name'] for x in r['memberships']),r['status']['original'],r['status']['translation'],r['status']['review'],r['path']])
    update_reading_folder(ROOT, rows)
    print(f'Generated indexes and Chinese reading copies: {len(rows)} records')
if __name__=='__main__':main()
