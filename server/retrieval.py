"""Deterministic local sparse-vector retrieval (TF-IDF) and extractive answers."""
import math
import re
from collections import Counter

STOP=set('a an the and or of for to in is are was were be by on with from as it this that can how what when where who which does do should og eller av for til i er var med på fra som det den de en et hvordan hva når hvor hvem hvilken skal kan'.split())
def tokens(text):
    return [t for t in re.findall(r"[^\W_]+",text.casefold(),re.UNICODE) if t not in STOP and len(t)>1]
def chunks(text,limit=850,overlap=110):
    text=re.sub(r'\s+',' ',text).strip()
    if not text:return []
    out=[]; start=0
    while start<len(text):
        end=min(len(text),start+limit)
        if end<len(text):
            split=text.rfind(' ',start+limit//2,end)
            if split>start:end=split
        part=text[start:end].strip()
        if part:out.append(part)
        if end>=len(text):break
        start=max(start+1,end-overlap)
        next_space=text.find(' ',start,end)
        if next_space>=0:start=next_space+1
    return out
def query_tokens(query):
    words=tokens(query)
    # Transparent domain-specific lexical expansion, not semantic embeddings.
    if "deadline" in words or "frist" in words:
        words += ["submit","within","days","frist","innen","dager"]
    return words
def rank(query,rows,k=5):
    q=Counter(query_tokens(query))
    if not q or not rows:return []
    counts=[Counter(tokens(row['text']+' '+row.get('title','')+' '+row.get('locator',''))) for row in rows]
    df=Counter()
    for terms in counts:df.update(terms.keys())
    n=len(counts);idf={t:math.log((n+1)/(freq+1))+1 for t,freq in df.items()}
    qv={t:(1+math.log(v))*idf.get(t,math.log(n+1)+1) for t,v in q.items()}
    qnorm=math.sqrt(sum(v*v for v in qv.values()))
    scored=[]
    for row,terms in zip(rows,counts):
        norm=math.sqrt(sum(((1+math.log(v))*idf[t])**2 for t,v in terms.items()))
        if not norm:continue
        score=sum(qv[t]*(1+math.log(terms[t]))*idf[t] for t in qv.keys()&terms.keys())/(qnorm*norm)
        if score>=0.075:scored.append({**row,'score':round(score,4)})
    return sorted(scored,key=lambda r:(-r['score'],r['id']))[:k]
def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+',text) if len(s.strip())>=12]
def answer(query,ranked):
    """Return exact extracts with references; never invent a factual answer."""
    if not ranked:return {'answer':'No sufficiently relevant passages were found. Try a more specific question or upload another document.','sources':[],'method':'extractive'}
    q=set(query_tokens(query)); candidates=[]
    for i,row in enumerate(ranked):
        for sentence in sentences(row['text']):
            terms=set(tokens(sentence)); shared=len(q&terms)
            if shared:
                score=shared/math.sqrt(max(len(terms),1))+row['score']*.3
                candidates.append((score,i,sentence))
    candidates.sort(key=lambda x:-x[0]);selected=[];seen=set()
    for _,i,sentence in candidates:
        normalized=' '.join(sentence.split()).casefold()
        if normalized in seen:continue
        seen.add(normalized);selected.append((i,sentence))
        if len(selected)>=3:break
    if not selected:return {'answer':'No sufficiently relevant sentence was found in the retrieved passages.','sources':[],'method':'extractive'}
    indexes=list(dict.fromkeys(i for i,_ in selected)); mapping={i:j+1 for j,i in enumerate(indexes)}
    return {'answer':'\n\n'.join(f'{sentence} [{mapping[i]}]' for i,sentence in selected),'sources':[{'citation':mapping[i],**ranked[i]} for i in indexes],'method':'extractive'}
def summary(rows):
    seen=set();out=[]
    for row in rows:
        for sentence in sentences(row['text']):
            if sentence.casefold() not in seen:
                seen.add(sentence.casefold());out.append({'text':sentence,'locator':row['locator']})
                if len(out)>=5:return out
    return out
