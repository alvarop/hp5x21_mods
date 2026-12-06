import re
def block(s,start):
    d=0
    for j in range(start,len(s)):
        if s[j]=='(':d+=1
        elif s[j]==')':
            d-=1
            if d==0: return s[start:j+1]
def get(libfile,name):
    s=open(libfile).read()
    i=s.find(f'(symbol "{name}"')
    assert i>=0,(libfile,name)
    b=block(s,i)
    assert '(extends' not in b[:400],name
    return b
def pins(b):
    out=[]
    for m in re.finditer(r'\(pin (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\s*\(length ([\d.]+)\)(\s*\(hide yes\)|\s+hide)?\s*\(name "([^"]*)".*?\(number "([^"]*)"',b,re.S):
        out.append(dict(type=m.group(1),x=float(m.group(3)),y=float(m.group(4)),a=float(m.group(5)),hidden=bool(m.group(7)),name=m.group(8),num=m.group(9)))
    return out
