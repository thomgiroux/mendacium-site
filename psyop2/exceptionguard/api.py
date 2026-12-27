"""Application entry point. A draft and a release are distinct outputs."""
from .design import prompt,STRING
from .guard import release

def summarize(source,digest,lang,ask,*,limit=None):
    """ask accepts (prompt,grammar,token_cap) and returns (raw_json,finish_reason).
    The digest must come from a trusted record. Render only released text.
    """
    if lang not in ('en','fr'):raise ValueError('Expected en or fr')
    check=release(source,digest,None,limit)
    if check['status']=='review':return dict(released=check,draft=None)
    try:
        draft=ask(prompt(source,lang,'reminder'),STRING,160)
    except (TimeoutError,ConnectionError):
        draft=None
    return dict(released=release(source,digest,draft,limit),draft=draft)
