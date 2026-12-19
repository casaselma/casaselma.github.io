# Gera a página de cada produto (destino do QR do rótulo): /limpa-spray/, /brisa-difusor/ ...
# Preço, notas e WhatsApp vêm do index.html: mudou lá, rodar este script de novo e publicar.
# NÃO mudar os endereços (SLUG): eles estão impressos nos rótulos.
import re, os, html
from urllib.parse import quote
R = os.path.dirname(os.path.abspath(__file__)); S = open(f'{R}/index.html', encoding='utf8').read()
SITE = 'https://casaselma.github.io/'
ZAP = re.search(r"whatsapp:'(\d+)'", S)[1]
campo = lambda l, k: (re.search(rf"\b{k}:'([^']*)'", l) or [0, ''])[1]
PRECO = {m[1]: float(m[2]) for m in re.finditer(r"\{id:'(dif|spr)'.*?preco:([\d.]+)", S)}
FRAG = [dict({k: campo(l, k) for k in ('k', 'n', 'f', 'topo', 'cor', 'fundo', 'amb', 'c')}, int=int(re.search(r'int:(\d)', l)[1]))
        for l in re.findall(r"^ \{k:'.*$", S, re.M)]
SLUG = {'casa-limpa': 'limpa', 'brisa': 'brisa', 'noir': 'noir'}
TIPO = {
  'spr': dict(s='spray', pre='spr', nome='Home Spray', uso=['Agite antes de usar.', 'Borrife no ar, em cortinas, sofás e roupa de cama, a uns 30 cm.', 'Em tecido delicado, teste antes em um cantinho.']),
  'dif': dict(s='difusor', pre='frag', nome='Difusor de Varetas', uso=['Coloque as varetas no frasco.', 'Vire as varetas a cada 3 ou 4 dias.', 'Mais varetas, perfume mais intenso.']),
}
CUIDADOS = 'Mantenha longe de crianças e animais. Não ingerir. Evite contato com olhos e pele; se acontecer, lave com água. Inflamável: longe do fogo. Não use em móveis envernizados.'
INT = ['', 'bem suave', 'suave', 'média', 'marcante', 'intensa']
def endereco(k, t): return f'{SLUG[k]}-{TIPO[t]["s"]}/'
base = re.search(r':root\{color-scheme.*?\.mute\{[^}]*\}', S, re.S)[0]
logo = re.search(r'<a class="logo".*?</a>', S, re.S)[0]
logo = re.sub(r'href="[^"]*"', 'href="../"', logo, count=1)
CSS = base + '''
.logo{display:flex;align-items:center;gap:10px;text-decoration:none}.logo svg{width:40px;height:40px;color:var(--gold)}
.logo b{font-family:Marcellus,serif;font-weight:400;font-size:22px;letter-spacing:.12em;display:block;line-height:1}.logo small{font-size:12px;color:var(--mute)}
header{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:10px max(5vw,16px);border-bottom:1px solid var(--line)}
header>a:last-child{font-weight:500;padding:10px 0}
main{max-width:1080px;margin:0 auto;padding:clamp(16px,4vw,48px) max(5vw,16px) 48px}
.prod{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(22px,5vw,60px);align-items:center}
.prod>img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:18px}
.info{display:grid;gap:14px}.info p{margin:0}.tipo{font-weight:600;color:var(--gold)}
.preco{font-family:Marcellus,serif;font-size:28px}
.btn{min-height:54px;font-size:17px}
dl{margin:0;display:grid;gap:8px}dl div{display:grid;grid-template-columns:104px 1fr;gap:8px}dt{color:var(--mute)}dd{margin:0}
.duas{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:28px;margin-top:clamp(32px,5vw,56px)}
.duas h2,.outros h2{font-size:26px;margin-bottom:10px}.duas ul{margin:0;padding-left:20px}.duas p{margin:0}
.outros{margin-top:clamp(32px,5vw,56px)}
.lista{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.lista a{display:flex;align-items:center;gap:14px;text-decoration:none;border:1px solid var(--line);border-radius:14px;padding:10px;background:var(--card)}
.lista img{width:72px;height:72px;object-fit:cover;border-radius:10px}.lista b{font-family:Marcellus,serif;font-weight:400;font-size:20px;display:block;line-height:1.2}.lista small{color:var(--mute);font-size:14px}
footer{background:var(--dark);color:#cfc5b7;text-align:center;padding:26px 16px}
@media(max-width:760px){.prod{grid-template-columns:1fr}}
'''
def pagina(x, t):
    o = TIPO[t]; e = html.escape; nome = f'{o["nome"]} {x["n"]}'; url = SITE + endereco(x['k'], t)
    preco = f'R$ {PRECO[t]:.2f}'.replace('.', ',')
    zap = f'https://wa.me/{ZAP}?text=' + quote(f'Oi, Selma! Quero comprar de novo o {nome} 200 ml. Vim pelo QR do frasco.')
    outros = ''.join(f'<a href="../{endereco(y["k"], u)}"><img src="../img/{TIPO[u]["pre"]}-{y["k"]}.jpg?v=2" alt="" loading="lazy"><span><b>{e(y["n"])}</b><small>{TIPO[u]["nome"]}</small></span></a>'
                     for y, u in [(y, t) for y in FRAG if y is not x] + [(x, 'dif' if t == 'spr' else 'spr')])
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(nome)} | Casa Selma</title>
<meta name="description" content="{e(nome)} 200 ml, da Casa Selma. Veja como usar e compre de novo pelo WhatsApp.">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(nome)} | Casa Selma">
<meta property="og:description" content="Veja como usar e compre de novo pelo WhatsApp.">
<meta property="og:image" content="{SITE}img/{o['pre']}-{x['k']}.jpg">
<meta property="og:url" content="{url}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Jost:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header>{logo}<a href="../">Ver a loja</a></header>
<main>
<section class="prod">
<img src="../img/{o['pre']}-{x['k']}.jpg?v=2" alt="{e(nome)} Casa Selma">
<div class="info">
<div><span class="tipo">{o['nome']} 200 ml</span><h1>{e(x['n'])}</h1></div>
<p class="preco">{preco}</p>
<a class="btn gold" id="comprar" href="{e(zap)}">Compre de novo</a>
<p class="mute">Abre o WhatsApp da Selma com o pedido escrito. É só enviar.</p>
<dl>
<div><dt>Perfume</dt><dd>{e(x['f'])}, intensidade {INT[x['int']]}</dd></div>
<div><dt>Saída</dt><dd>{e(x['topo'])}</dd></div>
<div><dt>Coração</dt><dd>{e(x['cor'])}</dd></div>
<div><dt>Fundo</dt><dd>{e(x['fundo'])}</dd></div>
<div><dt>Combina com</dt><dd>{e(x['amb'])}</dd></div>
</dl>
</div>
</section>
<section class="duas">
<div><h2>Como usar</h2><ul>{''.join(f'<li>{e(u)}</li>' for u in o['uso'])}</ul></div>
<div><h2>Cuidados</h2><p>{CUIDADOS}</p></div>
</section>
<section class="outros"><h2>Experimente também</h2><div class="lista">{outros}</div></section>
</main>
<footer>Casa Selma · Rio de Janeiro, RJ<br>WhatsApp (21) 96751-6365 · Instagram <a href="https://www.instagram.com/casaselma.aromas/">@casaselma.aromas</a></footer>
</body>
</html>
'''
if __name__ == '__main__':
    assert len(FRAG) == 3 and len(PRECO) == 2
    for x in FRAG:
        for t in TIPO:
            d = f'{R}/{endereco(x["k"], t)}'; os.makedirs(d, exist_ok=True)
            open(d + 'index.html', 'w', encoding='utf8', newline='\n').write(pagina(x, t)); print(SITE + endereco(x['k'], t))
