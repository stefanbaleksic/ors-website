# Frontalni iPhone 17 mokap (002.psd, grupa Lavender), okvir prebojen u roze (nijansa 330).
# Snimci ekrana prave se iz HTML-a prototipa sa alati/mokap-snimci-prototipa.js (#f=<tok>&dx=ra).
# Jedan telefon: {"screens":[null,null,"ekran.png"],"out":"x.png","hide":["1","3"],"width":1290}
# Senka iz PSD-a (Linear Burn) se ne prenosi na providnu pozadinu, pa je isključena; meku senku dodaje alati/mokap-senka.py.
# Tri telefona (levo, desno, sredina): {"screens":["kalendar.png","moja-bolest.png","danas.png"],"out":"telefoni.png","width":1200}
import sys,json;sys.path.insert(0,'alati')
from importlib import import_module; render = import_module("mokap-render").render
RC=lambda g:{f'{g}/iPhone 17':[(220,310,0.02,0.05,330,1.7,1.0)]}
args=json.loads(sys.argv[1])
rc={}
for g in ('1','2','3'): rc.update(RC(g))
render('002.psd','Lavender',args['screens'],args['out'],hide=tuple(args.get('hide',()))+('Shadow',),nobg=True,width=args.get('width'),recolor=rc,crop=args.get('crop'))
