"""Pure contracts for local full-text review drafts; never scientific approval."""
import hashlib


def chunks(text: str, size: int = 6000) -> list[dict]:
    if not isinstance(text,str) or not text or not 1000<=size<=6000:raise ValueError('Bounded nonempty text required')
    return [{'index':i//size,'start':i,'end':min(i+size,len(text)),'text':text[i:i+size]}
            for i in range(0,len(text),size)]


def checked_draft(data: dict, source: str, start: int) -> dict:
    if not isinstance(data,dict) or set(data)!={'summary','excerpts'}:raise ValueError('Exact draft fields required')
    if not isinstance(data['summary'],str) or len(data['summary'])>600:raise ValueError('Bounded draft summary required')
    if not isinstance(data['excerpts'],list) or len(data['excerpts'])>2:raise ValueError('At most two excerpts')
    verified=[];rejected=[]
    for entry in data['excerpts']:
        if not isinstance(entry,dict) or set(entry)!={'quote','topic'}:raise ValueError('Exact excerpt fields required')
        q=entry['quote'];topic=entry['topic']
        if not isinstance(q,str) or not 20<=len(q)<=220:raise ValueError('Bounded quote required')
        if topic not in {'material','geometry','mechanics','transport','chemistry','validation','limitations','other'}:raise ValueError('Unsupported topic')
        at=source.find(q)
        if at<0:rejected.append({'quote':q,'reason':'NOT_AN_EXACT_SOURCE_SUBSTRING'});continue
        verified.append({'quote':q,'topic':topic,'start_character':start+at,'end_character':start+at+len(q),
                         'status':'EXACT_TEXT_MATCH_ONLY','scientific_status':'NEEDS_REVIEW'})
    return {'summary':data['summary'],'summary_status':'UNVERIFIED_LOCAL_LLM_DRAFT','verified_excerpts':verified,
            'rejected_excerpts':rejected,'status':'NEEDS_REVIEW','approved_parameter_values':[]}


def text_sha(text):return hashlib.sha256(text.encode('utf-8')).hexdigest()
