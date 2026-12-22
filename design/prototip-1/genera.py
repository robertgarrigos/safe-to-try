#!/usr/bin/env python3
"""Genera el PDF del prototip en paper a partir de cards/ca/*.json (cal Google Chrome)."""
import html, json, pathlib, subprocess, tempfile

AQUI = pathlib.Path(__file__).resolve().parent
ARREL = AQUI.parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
e = html.escape
reptes = [json.loads(f.read_text("utf-8")) for f in sorted((ARREL / "cards/ca").glob("*.json"))]
NOMS = {"objeccio": "Objecció", "preocupacio": "Preocupació", "preferencia": "Preferència", "recurs": "Recurs"}

CSS = """
@page { size: A4; margin: 0 }
@page ample { size: A4 landscape; margin: 0 }
* { box-sizing: border-box; margin: 0 }
body { font: 10.5pt/1.42 'Avenir Next', Avenir, Helvetica, sans-serif; color: #111 }
.full { width: 210mm; height: 297mm; padding: 16mm 18mm; break-after: page; overflow: hidden; position: relative }
.full:last-child { break-after: auto }
.ample { page: ample; width: 297mm; height: 210mm; padding: 10mm 12mm }
.cartes { padding: 16.5mm 10.5mm; display: grid; grid-template-columns: repeat(3, 63mm); grid-template-rows: repeat(3, 88mm) }
h1 { font-size: 23pt; line-height: 1.1; margin-bottom: 3mm }
h2 { font-size: 13pt; margin: 5mm 0 1.5mm; border-bottom: .5mm solid #111 }
p, ul, ol { margin-bottom: 2mm } ul, ol { padding-left: 5.5mm }
table { width: 100%; border-collapse: collapse; margin: 1.5mm 0 3mm }
td, th { border: .25mm solid #555; padding: 1.3mm 2mm; text-align: left; vertical-align: top }
th { background: #e6e6e6 }
.nota { border: .5mm solid #111; padding: 2.5mm 3.5mm; margin: 3mm 0 }
.regles { font-size: 12pt; padding-top: 13mm } .regles h2 { font-size: 15pt } .regles h2:first-child { margin-top: 0 } .regles li { margin-bottom: 1mm }
.num { position: absolute; bottom: 9mm; right: 18mm; font-size: 8.5pt }
.carta { border: .25mm dashed #777; padding: 5mm; display: flex; flex-direction: column }
.cap { display: flex; justify-content: space-between; align-items: baseline; font-size: 8pt; font-weight: 700;
  text-transform: uppercase; letter-spacing: .05em; border-bottom: .4mm solid #111; padding-bottom: 1.2mm }
.cap b { font-size: 15pt; line-height: 1 }
.cos { flex: 1; display: flex; flex-direction: column; justify-content: center; font-size: 11.5pt; line-height: 1.36 }
.peu { font-size: 7.5pt; line-height: 1.3; color: #333 }
.repte { border: .25mm dashed #777 } .repte .cos { font-size: 10pt; line-height: 1.34 } .repte h3 { font-size: 14pt; line-height: 1.12; margin-bottom: 2.5mm }
.solucio { transform: rotate(180deg); padding: 4mm } .solucio .cos { font-size: 7.4pt; line-height: 1.24; justify-content: flex-start; padding-top: 1.5mm }
.solucio .cos p { margin-bottom: 1.1mm }
.pista { display: flex; gap: 1.5mm; margin: 1mm 0 3mm }
.pista div { flex: 1; height: 20mm; border: .4mm solid #111; display: flex; align-items: center; justify-content: center; font-size: 17pt; font-weight: 700; flex-direction: column; line-height: 1.1 }
.pista small { font-size: 6.5pt; font-weight: 400 }
.passos { display: grid; grid-template-columns: repeat(7, 1fr); gap: 2mm }
.passos div { border: .4mm solid #111; padding: 2.2mm; font-size: 10pt; line-height: 1.32; min-height: 80mm }
.passos h3 { font-size: 12pt; line-height: 1.15; margin-bottom: 1.5mm } .passos i { display: block; margin-bottom: 1.5mm }
.tres { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; margin-top: 4mm; font-size: 11pt } .tres h3 { font-size: 11pt }
.acord { height: 78mm; border: .4mm solid #111; padding: 3mm 4mm; margin-bottom: 4mm; display: flex; flex-direction: column; justify-content: space-between }
.linia { border-bottom: .25mm solid #777; height: 8mm }
.meitat { height: 148.5mm; padding: 9mm 18mm } .meitat + .meitat { border-top: .25mm dashed #777 }
.meitat h1 { font-size: 16pt } .meitat .linia { height: 6.5mm }
"""

def carta_veu(r, i, v):
    return (f'<div class="carta"><div class="cap"><span>Veu</span><b>{r["id"]}{i}</b></div>'
            f'<div class="cos">{e(v["text"])}</div>'
            '<div class="peu">Només per a tu. No l\'ensenyis ni la llegeixis en veu alta: explica-la amb les teves paraules quan toqui.</div></div>')

def full_cartes(r):
    sol = ""
    for i, v in enumerate(r["veus"], 1):
        n = f'<p><b>{r["id"]}{i} · {NOMS[v["tipus"]]}.</b> '
        if v["tipus"] == "objeccio":
            n += f'Resolta si {e(v["resolta_si"])}. <i>Si no: {e(v["si_no"])}</i>'
        elif v["tipus"] == "recurs":
            n += f'Ajuda a resoldre {r["id"]}{v["ajuda"]}.'
        sol += n + "</p>"
    return ('<section class="full cartes">'
        f'<div class="carta repte"><div class="cap"><span>Repte</span><b>{r["id"]}</b></div><div class="cos"><h3>{e(r["titol"])}</h3><p>{e(r["motiu"])}</p><p><b>{e(r["necessitat"])}</b></p></div></div>'
        f'<div class="carta repte"><div class="cap"><span>Proposta</span><b>{r["id"]}</b></div><div class="cos"><p style="font-size:11pt">{e(r["proposta"])}</p></div><div class="peu">Copieu-la al full d\'acords si la canvieu.</div></div>'
        + "".join(carta_veu(r, i, v) for i, v in enumerate(r["veus"], 1))
        + f'<div class="carta solucio"><div class="cap"><span>Solució · no la miris</span><b>{r["id"]}</b></div><div class="cos">{sol}</div></div></section>')

def acord(r):
    return (f'<div class="acord"><b>Repte {r["id"]} · {e(r["titol"])}</b><span>El nostre acord:</span>'
        + '<div class="linia"></div>' * 4 +
        '<span>Revisió:&nbsp; ☐ aviat (1 de temps) &nbsp;&nbsp; ☐ d\'aquí a un any (gratis)</span>'
        '<span>Preocupació que anotem (només una):</span><div class="linia"></div>'
        '<span>Objeccions resoltes: ____ &nbsp; no resoltes: ____ &nbsp; Preocupació encertada: ☐ &nbsp; <b>Confiança ara: ____</b></span></div>')

PORTADA = """<section class="full"><h1>Safe to Try</h1><p><b>Prototip 1 per a una primera prova de joc.</b> Decidir per consentiment, jugant. De 3 a 6 persones, a partir de 12 anys, uns 60 minuts.</p>
<h2>Què hi ha en aquest PDF</h2>
<table><tr><th>Full</th><th>Contingut</th><th>Còpies</th></tr>
<tr><td>1</td><td>Aquesta guia, per a qui organitza la prova</td><td>1</td></tr>
<tr><td>2-4</td><td>Regles</td><td>1 o 2</td></tr>
<tr><td>5</td><td>Tauler: confiança, temps i passos</td><td>1</td></tr>
<tr><td>6-8</td><td>Reptes A, B i C (9 cartes cada un)</td><td>1</td></tr>
<tr><td>9</td><td>Full d'acords</td><td>1</td></tr>
<tr><td>10</td><td>Full d'observació, per a qui mira</td><td>1</td></tr>
<tr><td>11</td><td>Qüestionari</td><td>1 per persona</td></tr></table>
<h2>Preparar el material</h2><ol>
<li>Imprimeix a una cara i al <b>100 %</b>, sense «ajustar a la pàgina». Pot ser en blanc i negre. Millor en paper gruixut.</li>
<li>Retalla les cartes per les línies de punts. La <b>solució</b> és la carta que surt cap per avall, a baix a la dreta. Les ha de retallar algú que no jugui.</li>
<li>Fes tres piles, una per a cada repte, amb la solució a sota de tot i cap per avall.</li>
<li>Busca <b>3 monedes</b> per marcar el tauler, i llapis.</li></ol>
<h2>El dia de la prova</h2><ol>
<li>Reparteix el qüestionari i fes omplir només la <b>part 1, abans d'explicar res</b>. Després, fes-los doblegar el full per la meitat.</li>
<li>Dona les regles i <b>no expliquis el joc</b>. Han d'aprendre'l llegint. Si s'encallen més de dos minuts, ajuda'ls i apunta on ha estat.</li>
<li>Mira i omple el full d'observació. No diguis si una objecció és vàlida, encara que t'ho preguntin.</li>
<li>En acabar, feu el tancament i la <b>part 2</b> del qüestionari.</li></ol>
<div class="nota"><b>Si teniu poc temps:</b> jugueu només el repte A i comenceu a Temps 4, o A i B i comenceu a Temps 7. En aquest cas no mireu la taula de resultat final, que està pensada per a tres reptes.</div>
<p><b>Què volem saber:</b> si s'entén sense explicacions, si hi ha moments de dubte de debò i si, en acabar, tothom sap distingir una objecció d'una preferència. Els números encara no s'han provat: és normal que calgui canviar-los.</p>
</section>"""

REGLES = """<section class="full regles"><h1>Regles</h1>
<p>Sou un grup que ha de prendre tres decisions. No voteu ni busqueu que agradi a tothom: busqueu un acord <b>prou bo per ara i prou segur per provar-lo</b>. Guanyeu o perdeu plegats.</p>
<p>Cadascú sap coses que els altres no saben. Algunes són riscos que el grup ha de conèixer. D'altres no. Les cartes no diuen quines són: ho heu de descobrir parlant.</p>
<h2>Què hi pot haver en una carta</h2>
<table><tr><th style="width:27%">Objecció</th><td>Un motiu per no tirar endavant la proposta tal com està: un dany, un risc o una millora que val la pena. <b>Cal canviar la proposta.</b></td></tr>
<tr><th>Preocupació</th><td>Una sospita que ara no podeu demostrar. <b>S'anota, però no atura l'acord.</b></td></tr>
<tr><th>Preferència</th><td>«A mi m'agradaria més…». <b>S'escolta, però no cal fer-hi res.</b></td></tr>
<tr><th>Recurs</th><td>Una cosa que pot ajudar. <b>S'ofereix quan milloreu la proposta.</b></td></tr></table>
<div class="nota"><b>Exemple.</b> El grup vol sopar divendres a cal Jan.<br>— «En Jan fa obres i no hi ha cuina.» Si no canviem res, no podrem sopar: <b>objecció</b>. Canviem de casa.<br>— «Potser plourà.» No ho sabem i el sopar és a dins: com a molt, <b>preocupació</b>.<br>— «M'agrada més dissabte.» Divendres també pot venir: <b>preferència</b>.</div>
<h2>Preparació</h2><ol>
<li>Poseu el tauler al mig, amb una moneda a <b>Confiança 5</b>, una a <b>Temps 10</b> i una al <b>pas 1</b>.</li>
<li>Trieu qui facilita el repte A. Llegeix en veu alta les frases del tauler i també juga. Canvieu de persona a cada repte.</li>
<li>Deixeu la solució cap per avall. Barregeu les 6 cartes de veu del repte i repartiu-les <b>totes</b>, encara que a algú n'hi toquin més.</li>
<li>Cadascú llegeix les seves en silenci. No es poden ensenyar en tot el repte.</li></ol>
<span class="num">Regles 1/3</span></section>
<section class="full regles"><h2>Com es juga un repte</h2>
<ol><li><b>El motiu.</b> Llegiu la carta de repte. Tothom entén què passa i què cal?</li>
<li><b>La proposta.</b> Llegiu-la. Només s'hi val a preguntar «què vol dir…?», no «per què…?». Encara no expliqueu què sabeu.</li>
<li><b>Resposta breu.</b> Una frase cadascú: què us sembla la proposta, d'entrada? Ningú no replica. Podeu insinuar que sabeu alguna cosa, però no expliqueu la carta.</li>
<li><b>Les mans.</b> Compteu fins a tres i ensenyeu la mà tots alhora:<br><b>Polze amunt:</b> endavant. <b>Palmell vertical, fent girar una mica la mà:</b> tinc una preocupació. <b>Palmell amunt:</b> tinc una possible objecció.<br>Si dubteu entre totes dues coses, palmell amunt. Si no hi ha cap palmell amunt, aneu al pas 6.</li>
<li><b>Comprovar i millorar.</b> Trieu <b>una</b> persona amb el palmell amunt i comproveu el seu argument (vegeu «Pas 5», a sota). Després torneu al pas 4.</li>
<li><b>L'acord.</b> Celebreu-ho! Escriviu l'acord i trieu la revisió. Qui tingui una preocupació la diu en una frase, i en podeu anotar <b>una</b>.</li>
<li><b>La prova.</b> Gireu la solució i mireu què ha passat.</li></ol>
<h2>Pas 5: comprovar un argument</h2>
<p><b>Pagueu 1 de temps.</b> La persona explica el que sap amb les seves paraules. El grup es pregunta, si no canviem res:</p>
<ol><li>Ens portarà a un resultat que volem evitar?</li><li>Ens exposa a un risc que no volem córrer?</li><li>Ens perdem una millora que val la pena?</li></ol>
<ul><li><b>Tothom veu que sí a alguna:</b> és una objecció. Canvieu la proposta entre tots fins que quedi resolta. Canviar-la no costa temps. Ara és el moment d'oferir recursos.</li>
<li><b>Tothom veu que no:</b> no és una objecció. La proposta no canvia. Si és una sospita, la podreu anotar al pas 6.</li>
<li><b>No hi esteu d'acord:</b> qui no ho veu clar diu per què. Després, qui havia parlat diu què queda del seu argument. Si encara no ho resoleu, pagueu 1 de temps més per continuar o deixeu-ho com a preocupació.</li></ul>
<p>Cada carta es comprova una sola vegada. <b>Si us quedeu sense temps, no podeu comprovar res més</b>, ni en aquest repte ni en els següents: aneu al pas 6 amb la proposta tal com està. Tampoc no podreu triar «revisar aviat».</p>
<span class="num">Regles 2/3</span></section>
<section class="full regles"><h2>Pas 6: la revisió</h2>
<table><tr><th></th><th>Cost</th><th>Cada objecció no resolta</th></tr><tr><th>Revisar aviat</th><td>1 de temps</td><td>−1 de confiança</td></tr><tr><th>Revisar d'aquí a un any</th><td>Gratis</td><td>−2 de confiança</td></tr></table>
<h2>Pas 7: la confiança</h2>
<p>Cada repte amaga objeccions i preocupacions. No us direm quantes n'hi ha fins que gireu la solució.</p>
<p>Per saber si una objecció està resolta, llegiu el <b>«Resolta si…»</b> de la solució i mireu si el vostre acord ho compleix. Compta el que heu escrit, no el que heu dit. Moveu la moneda:</p>
<ul><li><b>+1</b> per cada objecció de la solució que el vostre acord resol. Compta encara que qui tenia la carta no hagi dit res i l'hàgiu resolta per casualitat.</li>
<li><b>−1 o −2</b> per cada objecció no resolta, segons la revisió que heu triat.</li>
<li><b>+1</b> si la preocupació anotada és la de la solució.</li></ul>
<p>La solució no és un jutge. Si heu entès una carta d'una altra manera, parleu-ne: val més que el punt.</p>
<h2>Final de la partida</h2>
<p>Si en acabar un repte la confiança és 0 o menys, el cercle es trenca i la partida s'acaba. Després del tercer repte:</p>
<table><tr><th>1-7</th><td>Un cercle fràgil: us han quedat massa coses per dir.</td></tr><tr><th>8-11</th><td>Un cercle que funciona.</td></tr><tr><th>12-14</th><td>Un cercle que aprèn: us escolteu i sabeu què cal resoldre i què no.</td></tr></table>
<h2>Tancament</h2><p>Cinc minuts, una ronda per a cada pregunta:</p><ul><li>Què ha estat a punt de quedar sense dir?</li><li>En quina decisió real ens hauria anat bé fer això?</li></ul>

<span class="num">Regles 3/3</span><p style="font-size:8pt;position:absolute;bottom:16mm;left:18mm;right:18mm">Safe to Try, de Robert Garrigós i col·laboradors. CC BY-SA 4.0. Procés adaptat del patró «Consent Decision-Making» de Sociocracy 3.0, de Bernhard Bockelbrink, James Priest i Liliana David (patterns.sociocracy30.org), CC BY-SA 4.0. Aquest joc no té el seu aval. github.com/robertgarrigos/safe-to-try</p></section>"""

def pista(vals, marques):
    return '<div class="pista">' + "".join(f'<div>{v}<small>{marques.get(v, "")}</small></div>' for v in vals) + "</div>"

PASSOS = [
 ("1. El motiu", "«Què passa i què ens cal? Ho entén tothom?»", "Llegiu el repte."),
 ("2. La proposta", "«Hi ha cap pregunta per entendre-la?»", "Només «què vol dir…?»."),
 ("3. Resposta breu", "«Què us sembla, d'entrada? Una frase cadascú.»", "Ningú no replica."),
 ("4. Les mans", "«Un, dos, tres: mans!»", "<b>Polze amunt:</b> endavant<br><b>Palmell vertical, girant una mica:</b> preocupació<br><b>Palmell amunt:</b> possible objecció<br><br>Cap palmell amunt? <b>Al pas 6.</b>"),
 ("5. Comprovar i millorar", "«Explica'ns què saps.»<br>«Algú no ho veu com una objecció?»<br>«Com ho resolem?»", "Pagueu 1 de temps.<br><b>Torneu al pas 4.</b>"),
 ("6. L'acord", "«Tenim un acord!»<br>«Quan el revisem?»<br>«Quina preocupació anotem?»", "Aviat: 1 de temps.<br>D'aquí a un any: gratis."),
 ("7. La prova", "«Girem la solució.»", "+1 objecció resolta<br>−1 / −2 no resolta<br>+1 preocupació encertada"),
]
TAULER = ('<section class="full ample"><b>CONFIANÇA</b>' + pista(range(15), {0: "es trenca", 5: "inici", 8: "funciona", 12: "aprèn"})
  + '<b>TEMPS</b> (per a tota la partida)' + pista(range(10, -1, -1), {10: "inici", 0: "s'ha acabat"})
  + '<b>PASSOS</b> (qui facilita llegeix les frases)<div class="passos" style="margin-top:1mm">' + "".join(f"<div><h3>{a}</h3><i>{b}</i>{c}</div>" for a, b, c in PASSOS)
  + '</div><div class="tres"><div><h3>És una objecció? Si no canviem res…</h3>1. Ens portarà a un resultat que volem evitar?<br>2. Ens exposa a un risc que no volem córrer?<br>3. Ens perdem una millora que val la pena?</div>'
  '<div><h3>Recordeu</h3>Una objecció és un regal: us diu què cal millorar.<br>Una preocupació s\'anota. Una preferència s\'escolta i prou.<br>No cal que sigui perfecte: prou bo per ara i prou segur per provar-ho.</div></div></section>')

OBS = ('<section class="full"><h1>Full d\'observació</h1><p>Data: _________ &nbsp; Persones: ______ &nbsp; Coneixien el consentiment: ____ &nbsp; Inici: ______ &nbsp; Final: ______</p>'
  '<table><tr><th style="width:43%"></th><th>Regles</th><th>Repte A</th><th>Repte B</th><th>Repte C</th></tr>'
  + "".join(f'<tr style="height:8mm"><td>{t}</td>' + ("<td></td>" if regles else '<td style="background:#ddd"></td>') + "<td></td>" * 3 + "</tr>" for t, regles in [
    ("Minuts", 1), ("Vegades que han hagut de consultar les regles", 0), ("Arguments comprovats", 0), ("Objeccions que han sortit (de 2)", 0),
    ("Preferències o preocupacions tractades com a objecció", 0), ("Objeccions que algú tenia i ha callat", 0), ("Revisió triada (aviat / un any)", 0),
    ("Confiança en acabar", 0), ("Temps que queda", 0), ("Hi ha algú que gairebé no hagi parlat?", 0)])
  + '</table>' + "".join(f'<h2>{t}</h2>' + '<div class="linia"></div>' * n for t, n in [
    ("On s'han encallat? Quina regla han entès malament?", 3), ("Quan han rigut, dubtat o discutit de debò?", 2), ("Han fet trampes sense voler? (explicar la carta abans d'hora, ensenyar-la…)", 2), ("Una sola cosa per canviar abans de la pròxima prova", 2)])
  + '<div class="nota" style="font-size:9pt;margin-top:5mm"><b>Respostes esperades del qüestionari</b> (no les ensenyis fins al final)<br>Local tancat: canviar la proposta (objecció). &nbsp; En blau: sense apuntar res (preferència).<br>Potser no vindrà gent: apuntar-ho (preocupació). &nbsp; No podrem pagar el lloguer: canviar la proposta (objecció).</div></section>')

FRASES = ["«Si ho fem dilluns, ens trobarem el local tancat.»", "«A mi m'agradaria més en blau.»", "«Potser no vindrà gaire gent, però no ho sé.»", "«Amb aquest pressupost no podrem pagar el lloguer.»"]
def caselles():
    return ('<p>El grup està a punt d\'aprovar una proposta i algú diu una d\'aquestes frases. <b>Què hauria de fer el grup?</b></p><table style="font-size:9.5pt"><tr><th style="width:37%">Algú diu…</th><th style="width:21%">Canviar la proposta abans d\'aprovar-la</th><th style="width:21%">Aprovar-la igualment i apuntar-ho per comprovar-ho més endavant</th><th style="width:21%">Aprovar-la igualment, sense apuntar res</th></tr>'
      + "".join(f"<tr><td>{f}</td><td></td><td></td><td></td></tr>" for f in FRASES) + "</table>")
Q = ('<div class="meitat"><h1>Qüestionari</h1><p>És anònim. Avaluem el joc, no a tu.</p><p><b>Part 1. Abans de jugar.</b> Marca una casella per frase.</p>' + caselles()
  + '</div><div class="meitat"><p><b>Part 2. Després de jugar.</b> Torna-ho a fer sense mirar la part 1.</p>' + caselles()
  + '<p>Explica amb les teves paraules què és una objecció:</p><div class="linia"></div>'
  '<p style="margin-top:2mm">M\'ho he passat bé: 1 2 3 4 5 &nbsp;·&nbsp; Les regles s\'entenen: 1 2 3 4 5 &nbsp;·&nbsp; Hi tornaria a jugar: sí / no</p><p>Què hi canviaries?</p><div class="linia"></div></div>')

doc = ('<!doctype html><html lang="ca"><meta charset="utf-8"><title>Safe to Try, prototip 1</title><style>' + CSS + "</style><body>" + PORTADA + REGLES + TAULER
  + "".join(map(full_cartes, reptes)) + '<section class="full" style="padding-top:12mm"><h1>Full d\'acords</h1>' + "".join(map(acord, reptes)) + "</section>"
  + OBS + '<section class="full" style="padding:0">' + Q + "</section></body></html>")
with tempfile.TemporaryDirectory() as t:
    f = pathlib.Path(t) / "p.html"
    f.write_text(doc, "utf-8")
    subprocess.run([CHROME, "--headless", "--disable-gpu", f"--user-data-dir={t}/perfil", "--no-pdf-header-footer",
                    f"--print-to-pdf={AQUI / 'safe-to-try-prototip-1.ca.pdf'}", f.as_uri()], check=True, stderr=subprocess.DEVNULL, timeout=90)
