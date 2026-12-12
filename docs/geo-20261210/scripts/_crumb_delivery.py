import glob
n=0
for p in glob.glob("/srv/leadgen/local/*/*/*/index.html"):
    s=open(p,encoding="utf-8").read()
    a='<a href="/qa-local-price.html">本地上门与报价问答</a>'
    if 'href="/delivery.html"' in s or a not in s:
        continue
    s=s.replace(a, a+' · <a href="/delivery.html">报价与交付清单</a>',1)
    open(p,"w",encoding="utf-8").write(s)
    n+=1
print("补 delivery 内链:", n)
