# Gera a página de cada produto (destino do QR do rótulo): /limpa-spray/, /brisa-difusor/ ...
# Notas e WhatsApp vêm do index.html: mudou lá, rodar este script de novo e publicar.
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
base = base.replace('color-scheme:light dark', 'color-scheme:light', 1)   # sempre clara: o Leandro não quer fundo preto (19/12)
logo = re.search(r'<a class="logo".*?</a>', S, re.S)[0]
logo = re.sub(r'href="[^"]*"', 'href="../"', logo, count=1)

# Textos: venda INDIRETA (19/12). Falam do perfume e da casa; sem preço e com o botão só no fim.
TXT = {
 'casa-limpa': dict(
  frase='Cheiro de roupa de cama limpa e janela aberta.',
  intro=['Tem cheiro que a gente reconhece antes de saber o nome. Casa Limpa é assim: lembra lençol recém-trocado, toalha dobrada, manhã de faxina terminada.',
         'É um perfume claro e macio, que não disputa espaço com nada. Ele fica ali, e a casa parece mais arrumada.'],
  saida='É o primeiro instante: um toque cítrico e os aldeídos, que dão aquela sensação de limpo, quase de sabão.',
  coracao='Aos poucos aparece o lado macio, com flor de algodão e lírio. É a parte que lembra tecido secando ao sol.',
  fundo='O que permanece é o almíscar branco, suave e aconchegante, como a roupa que acabou de sair da gaveta.',
  onde=[('Quarto', 'Combina com a hora de trocar a roupa de cama e deixa o ambiente tranquilo.'),
        ('Lavanderia', 'Prolonga a sensação de roupa limpa pela área de serviço.'),
        ('Sala e recepção', 'É discreto, então costuma agradar a quem chega, sem pesar.')],
  jeito='Para quem gosta de casa clara, perfume leve e cheiro que não chama atenção para si.'),
 'brisa': dict(
  frase='O ar fresco do litoral, dentro de casa.',
  intro=['Brisa é aquela primeira respirada funda quando se chega perto do mar. Tem o frescor da bergamota, o verde das folhas e um fundo de madeira clara, como a que a maré deixa na areia.',
         'É um perfume que abre o ambiente. Vai bem de manhã, em dia quente e em lugar onde se trabalha ou se recebe gente.'],
  saida='Começa com bergamota e hortelã: um frescor cítrico e gelado, que se percebe logo.',
  coracao='Depois vêm as notas marinhas e as folhas verdes. É aqui que ela lembra vento e maresia.',
  fundo='Por último ficam a madeira clara e o almíscar, que deixam o frescor mais redondo e confortável.',
  onde=[('Sala', 'Deixa o ambiente com cara de janela aberta, mesmo nos dias abafados.'),
        ('Escritório', 'O frescor acompanha bem a rotina de trabalho.'),
        ('Loja e recepção', 'Recebe quem entra com leveza e ajuda a criar uma lembrança do lugar.')],
  jeito='Para quem prefere perfume fresco a doce e gosta de casa ventilada.'),
 'noir': dict(
  frase='Luz baixa, madeira e um toque de especiaria.',
  intro=['Noir é o perfume do fim do dia. Quando a luz baixa e a casa desacelera, ele aparece com a madeira do cedro, o calor do âmbar e um leve picante de pimenta rosa.',
         'É o mais marcante dos três. Tem presença, e por isso um pouco já muda o ambiente.'],
  saida='Abre com bergamota e pimenta rosa: um brilho cítrico seguido de um picante delicado.',
  coracao='A lavanda encontra as especiarias. É o ponto em que o perfume esquenta e ganha corpo.',
  fundo='Cedro e âmbar ficam no ar, amadeirados e quentes. É a parte de que as pessoas mais se lembram.',
  onde=[('Sala', 'Combina com noite, visita e conversa longa.'),
        ('Escritório', 'Dá um ar sóbrio e elegante ao ambiente.'),
        ('Closet', 'O amadeirado conversa bem com couro, madeira e tecido.')],
  jeito='Para quem gosta de perfume com presença, ambientes aconchegantes e noites em casa.'),
}
DICA = {
 'spr': ('Um ritual de poucos segundos', [
   ('Antes de receber', 'Borrife no ar alguns minutos antes da visita. O perfume assenta e a casa recebe por você.'),
   ('Nos tecidos', 'Cortinas, sofás e roupa de cama seguram bem o perfume. Agite, mantenha uns 30 cm de distância e, em tecido delicado, teste antes em um cantinho.'),
   ('Na hora de dormir', 'Uma borrifada leve no quarto, um pouco antes de deitar, já marca o fim do dia.')]),
 'dif': ('Perfume o dia inteiro, sem fazer nada', [
   ('Onde deixar', 'Escolha um lugar por onde se passa: o aparador da entrada, a bancada, a mesa de canto. Evite sol direto e vento forte, que fazem o líquido evaporar mais rápido.'),
   ('As varetas', 'Elas levam o perfume do frasco para o ar. Vire-as a cada 3 ou 4 dias para renovar o aroma.'),
   ('A intensidade é sua', 'Com mais varetas, o perfume fica mais forte. Em ambientes pequenos, comece com poucas.')]),
}
CSS = base + '''
.logo{display:flex;align-items:center;gap:10px;text-decoration:none}.logo svg{width:40px;height:40px;color:var(--gold)}
.logo b{font-family:Marcellus,serif;font-weight:400;font-size:22px;letter-spacing:.12em;display:block;line-height:1}.logo small{font-size:12px;color:var(--mute)}
header{padding:10px max(5vw,16px);border-bottom:1px solid var(--line)}
main{overflow-x:clip}p{margin:0}h2{text-wrap:balance}
.faixa{max-width:1080px;margin:0 auto;padding:clamp(40px,7vw,84px) max(5vw,20px)}
.abre{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(24px,5vw,64px);align-items:center;padding-top:clamp(20px,4vw,52px)}
.abre img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:18px}
.txt{display:grid;gap:16px;font-size:18px}.tipo{color:var(--mute);font-size:16px}
.frase{font-family:Marcellus,serif;font-size:clamp(22px,2.6vw,28px);line-height:1.3;color:var(--gold)}
.abre a{justify-self:start;font-size:16px;padding:8px 0;text-underline-offset:4px}
.notas{background:color-mix(in srgb,var(--cor) 42%,#fff)}
.tres{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(22px,4vw,44px);margin-top:28px}
.tres h3{margin-bottom:8px}.tres .q{font-weight:600;margin-bottom:6px}
.notas .tres>div{border-top:2px solid var(--ink);padding-top:14px}
.jeito{margin-top:34px;font-family:Marcellus,serif;font-size:22px;line-height:1.35;max-width:30em}
.cuida{border-top:1px solid var(--line);margin-top:40px;padding-top:20px;color:var(--mute);font-size:15px;max-width:60em}.cuida b{color:var(--ink);font-weight:600}
.volta{background:var(--kraft2)}.volta .faixa{display:grid;gap:16px;justify-items:start}.volta p{max-width:36em;font-size:18px}
.lista{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:24px}
.lista a{text-decoration:none}.lista img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:14px;margin-bottom:10px}
.lista b{font-family:Marcellus,serif;font-weight:400;font-size:21px;display:block;line-height:1.2}.lista small{color:var(--mute);font-size:15px}
footer{border-top:1px solid var(--line);color:var(--mute);text-align:center;font-size:15px;padding:26px 16px}
@media(max-width:760px){.abre,.tres{grid-template-columns:1fr}.lista{gap:12px}.lista b{font-size:17px}.lista small{font-size:13px}.volta .btn{width:100%}}
'''
import hashlib
def foto(k, t):
    '''caminho da foto com carimbo do conteúdo, para o celular não mostrar foto antiga'''
    f = f'img/{TIPO[t]["pre"]}-{k}.jpg'
    return f + '?v=' + hashlib.md5(open(f'{R}/{f}', 'rb').read()).hexdigest()[:6]
def pagina(x, t):
    o = TIPO[t]; e = html.escape; w = TXT[x['k']]; nome = f'{o["nome"]} {x["n"]}'; url = SITE + endereco(x['k'], t)
    zap = f'https://wa.me/{ZAP}?text=' + quote(f'Oi, Selma! Quero comprar de novo o {nome} 200 ml. Vim pelo QR do frasco.')
    tit, dicas = DICA[t]
    tres = lambda itens: ''.join(f'<div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in itens)
    notas = ''.join(f'<div><h3>{a}</h3><p class="q">{e(q[0].upper() + q[1:])}</p><p>{e(d)}</p></div>'
                    for a, q, d in (('Saída', x['topo'], w['saida']), ('Coração', x['cor'], w['coracao']), ('Fundo', x['fundo'], w['fundo'])))
    outros = ''.join(f'<a href="../{endereco(y["k"], u)}"><img src="../{foto(y["k"], u)}" alt="" loading="lazy"><b>{e(y["n"])}</b><small>{TIPO[u]["nome"]}</small></a>'
                     for y, u in [(y, t) for y in FRAG if y is not x] + [(x, 'dif' if t == 'spr' else 'spr')])
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>{e(nome)} | Casa Selma</title>
<meta name="description" content="{e(w['frase'])} Conheça a fragrância {e(x['n'])}, da Casa Selma: as notas, os ambientes e como aproveitar melhor.">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(nome)} | Casa Selma">
<meta property="og:description" content="{e(w['frase'])}">
<meta property="og:image" content="{SITE}{foto(x['k'], t)}">
<meta property="og:url" content="{url}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Jost:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body style="--cor:{x['c']}">
<header>{logo}</header>
<main>
<section class="faixa abre">
<img src="../{foto(x['k'], t)}" alt="{e(nome)} Casa Selma">
<div class="txt">
<div><h1>{e(x['n'])}</h1><p class="tipo">{o['nome']} · 200 ml</p></div>
<p class="frase">{e(w['frase'])}</p>
{''.join(f'<p>{e(p)}</p>' for p in w['intro'])}
<a href="#de-novo">O seu está acabando?</a>
</div>
</section>
<section class="notas"><div class="faixa">
<h2>Como o perfume se revela</h2>
<div class="tres">{notas}</div>
<p class="jeito">{e(w['jeito'])}</p>
</div></section>
<section class="faixa"><h2>Onde ela se sente em casa</h2><div class="tres">{tres(w['onde'])}</div></section>
<section class="faixa" style="padding-top:0"><h2>{e(tit)}</h2><div class="tres">{tres(dicas)}</div>
<p class="cuida"><b>Cuidados.</b> {CUIDADOS}</p></section>
<section class="volta" id="de-novo"><div class="faixa">
<h2>Quando o frasco chegar ao fim</h2>
<p>Se {e(x['n'])} já virou o cheiro da sua casa, é só chamar a Selma. Ela combina tudo com você pelo WhatsApp.</p>
<a class="btn gold" id="comprar" href="{e(zap)}">Compre de novo</a>
</div></section>
<section class="faixa"><h2>Outros jeitos de perfumar a casa</h2><div class="lista">{outros}</div></section>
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
