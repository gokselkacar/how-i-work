"""Recompute the public retrieval counts using only Python's standard library."""
import csv
import json
from pathlib import Path
import sys


def load_rows(path):
    with path.open(encoding='utf-8') as stream:
        return list(csv.DictReader(stream, delimiter='|'))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def recount(folder, page, verbose=True):
    raw=page.read_text(encoding='utf-8')
    if page.suffix=='.json':
        data=json.loads(raw)
    else:
        marker='<script type="application/json" id="data">'
        require(raw.count(marker)==1, 'Cannot identify the recorded data')
        data=json.loads(raw.split(marker)[1].split('</script>',1)[0])['evaluation']
    docs=load_rows(folder/'fixtures/decisions.psv')
    require({r['project']+'.'+r['id']:r for r in docs}==data['docs'],'Source mismatch')
    trials=load_rows(folder/'fixtures/questions.psv')
    key=load_rows(folder/'labels/key.psv')
    cases={r['id']:r for r in data['cases']}
    require(len(key)==len(cases)==len(trials)==len(data['cases'])==80,'Missing or repeated case')
    require({q['id'] for q in key}=={q['id'] for q in trials}==cases.keys(),'Incorrect ID set')
    for q in trials:
        item=cases[q['id']]
        require(all(item[k]==v for k,v in q.items() if k!='task'),q['id']+' question changed')
    for k in key:
        item=cases[k['id']]
        require(item['need']==k['evidence'].split() and item['expected']==k['expected'],k['id']+' answer changed')
    require({r['project'] for r in trials if r['id'][0]=='D'}.isdisjoint(
            r['project'] for r in trials if r['id'][0]=='H'), 'Overlapping projects')
    for group, label in [('D','Development'),('H','Held out')]:
        rows=[r for r in cases.values() if r['id'].startswith(group)]
        require(len(rows)==40 and len(data['sets'][group])==8, 'Missing split or method')
        if verbose: print(label)
        for method,official in data['sets'][group].items():
            counts={k:[] for k in ['first','top3','shown','empty','both','conflict','wrongProject']}
            for r in rows:
                need=r['need']
                ranking=r['ranks'][method]
                require(len(ranking)==len(set(ranking))<=8, r['id']+' invalid ranking')
                counts['wrongProject'].append(any(data['docs'][k]['project']!=r['project'] for k in ranking))
                if len(need)==1:
                    counts['first'].append(need==ranking[:1])
                    counts['top3'].append(need[0] in ranking[:3])
                    counts['shown'].append(need[0] in ranking)
                elif len(need)==0:
                    counts['empty'].append(not ranking)
                else:
                    metric='both' if r['kind']=='missing' else 'conflict'
                    counts[metric].append(set(need).issubset(ranking[:3]))
            for k,flags in counts.items():
                require(official[k]==[sum(flags),len(flags)], f'{group} {method} {k} score mismatch')
            if verbose: print(f'  {method:<10}', ' '.join(f'{k} {sum(v)}/{len(v)}' for k,v in counts.items()))
        singles=[r for r in rows if len(r['need'])==1]
        recovered=[r['id'] for r in singles if not set(r['need']).intersection(r['ranks']['combined'])
                   and set(r['need']).issubset(data['history'][r['id']]['combined'])]
        if verbose: print('  Correct source only in combined history',', '.join(recovered))
    if verbose: print('All primary rank counts match.')
    return data


if __name__=='__main__':
    folder=Path(__file__).resolve().parent
    if not (folder/'fixtures').exists():
        folder=folder.parent
    target=folder/'site/index.html' if (folder/'site/index.html').exists() else folder/'index.html'
    recount(folder,Path(sys.argv[1]) if len(sys.argv)>1 else target)
