"""Optional online audit. Do not replace the frozen data."""
from .report import archive, PANEL
from .study import fetch


def verify():
    changed=[]
    docs=iter(archive()['docs'])
    for _,m,n,e,d in PANEL:
        for i in (m,n):
            expected=next(docs)
            try:
                actual=fetch(i,d,e,i==m)
                if actual!=expected:
                    changed.append(i)
                    print(i,'changed', [k for k in actual if actual[k]!=expected[k]])
            except Exception as ex:
                changed.append(i)
                print(i,'unverified',repr(ex))
    if changed:
        raise SystemExit('Review required for '+str(changed))
    print('52 records verified')


if __name__=='__main__':
    verify()
