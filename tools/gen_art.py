"""Original flat illustrations for the AST storefront (no third-party imagery)."""
import os
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'images', 'tech')
N, N2, R, G, L, W, S, K = '#13294B', '#24426F', '#B3202A', '#B7862B', '#DDE2E9', '#FFFFFF', '#8FA3BF', '#C9D3E0'
def wrap(body, bg='#EEF2F7'):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" role="img">'
            f'<rect width="400" height="300" fill="{bg}"/><circle cx="330" cy="58" r="90" fill="#E3E9F1"/>'
            f'<circle cx="60" cy="270" r="70" fill="#E6ECF3"/><ellipse cx="200" cy="262" rx="150" ry="12" fill="#D5DDE8"/>{body}</svg>')
A = {}
A['laptop'] = wrap(f'''<rect x="105" y="70" width="190" height="125" rx="8" fill="{N}"/><rect x="115" y="80" width="170" height="105" rx="3" fill="{N2}"/>
<rect x="128" y="94" width="80" height="8" rx="4" fill="{S}"/><rect x="128" y="110" width="140" height="6" rx="3" fill="#3C5A86"/><rect x="128" y="122" width="120" height="6" rx="3" fill="#3C5A86"/>
<rect x="128" y="140" width="62" height="32" rx="3" fill="{R}"/><rect x="198" y="140" width="70" height="32" rx="3" fill="#3C5A86"/>
<path d="M80 200h240l-18 50H98z" fill="{K}"/><path d="M80 200h240v8H80z" fill="{L}"/><rect x="175" y="232" width="50" height="8" rx="4" fill="{S}"/>''')
A['display'] = wrap(f'''<rect x="62" y="48" width="276" height="160" rx="8" fill="{N}"/><rect x="72" y="58" width="256" height="140" rx="3" fill="{W}"/>
<path d="M95 150c30-50 60 20 90-30s55 10 80-25" stroke="{R}" stroke-width="5" fill="none" stroke-linecap="round"/>
<circle cx="275" cy="92" r="18" fill="none" stroke="{N2}" stroke-width="4"/><rect x="95" y="72" width="70" height="8" rx="4" fill="{S}"/>
<path d="M280 160l24 22" stroke="{G}" stroke-width="7" stroke-linecap="round"/><rect x="185" y="208" width="30" height="34" fill="{S}"/><rect x="140" y="238" width="120" height="12" rx="6" fill="{N2}"/>''')
A['cart'] = wrap(f'''<rect x="120" y="58" width="160" height="170" rx="10" fill="{N}"/><rect x="132" y="70" width="136" height="146" rx="4" fill="{N2}"/>
''' + ''.join(f'<rect x="{140+i*16}" y="{80+r*66}" width="11" height="56" rx="2" fill="{[S,G,W,S,R,S,W,S][(i+r)%8]}"/>' for r in range(2) for i in range(8)) + f'''
<rect x="110" y="228" width="180" height="10" rx="5" fill="{N2}"/><circle cx="135" cy="248" r="9" fill="{N}"/><circle cx="265" cy="248" r="9" fill="{N}"/><rect x="183" y="44" width="34" height="14" rx="4" fill="{S}"/>''')
A['videobar'] = wrap(f'''<rect x="70" y="40" width="260" height="140" rx="6" fill="{N}"/><rect x="78" y="48" width="244" height="124" rx="3" fill="{N2}"/>
''' + ''.join(f'<g transform="translate({92+(i%3)*78},{56+(i//3)*58})"><rect width="70" height="50" rx="3" fill="#3C5A86"/><circle cx="35" cy="20" r="10" fill="{S}"/><path d="M17 50c3-14 33-14 36 0z" fill="{S}"/></g>' for i in range(6)) + f'''
<rect x="110" y="188" width="180" height="26" rx="13" fill="{N}"/><circle cx="200" cy="201" r="8" fill="{R}"/><circle cx="200" cy="201" r="3.5" fill="{N}"/>
''' + ''.join(f'<circle cx="{x}" cy="201" r="2.2" fill="{S}"/>' for x in (130,140,150,160,240,250,260,270)))
A['projector'] = wrap(f'''<path d="M150 150L60 60h280L250 150z" fill="#F7EBC9" opacity=".7"/><rect x="40" y="38" width="320" height="10" rx="5" fill="{N2}"/>
<rect x="120" y="150" width="190" height="70" rx="12" fill="{L}"/><rect x="120" y="150" width="190" height="16" rx="8" fill="{W}"/><circle cx="160" cy="185" r="24" fill="{N}"/><circle cx="160" cy="185" r="13" fill="{G}"/>
<rect x="210" y="176" width="80" height="6" rx="3" fill="{S}"/><rect x="210" y="190" width="60" height="6" rx="3" fill="{S}"/><circle cx="292" cy="208" r="4" fill="{R}"/><rect x="135" y="220" width="14" height="10" fill="{N2}"/><rect x="280" y="220" width="14" height="10" fill="{N2}"/>''')
A['doccam'] = wrap(f'''<rect x="120" y="215" width="170" height="24" rx="6" fill="{N}"/><path d="M175 215L215 110" stroke="{N2}" stroke-width="14" stroke-linecap="round"/>
<path d="M215 110L270 92" stroke="{N2}" stroke-width="12" stroke-linecap="round"/><rect x="255" y="78" width="46" height="34" rx="6" fill="{N}"/><circle cx="278" cy="112" r="10" fill="{G}"/><circle cx="278" cy="112" r="4" fill="{N}"/>
<path d="M232 238l30-14h80l-24 14z" fill="{W}" stroke="{L}"/><path d="M270 120l-20 100h70l-30-100z" fill="#F7EBC9" opacity=".6"/><circle cx="135" cy="227" r="4" fill="{R}"/>''')
A['rugged'] = wrap(f'''<rect x="110" y="55" width="180" height="190" rx="22" fill="{N}"/><rect x="100" y="70" width="22" height="50" rx="8" fill="{G}"/><rect x="278" y="180" width="22" height="50" rx="8" fill="{G}"/>
<rect x="100" y="180" width="22" height="50" rx="8" fill="{G}"/><rect x="278" y="70" width="22" height="50" rx="8" fill="{G}"/><rect x="128" y="75" width="144" height="150" rx="6" fill="{N2}"/>
<path d="M140 190l30-40 25 25 30-45 35 60z" fill="#3C5A86"/><circle cx="242" cy="100" r="12" fill="{G}"/><rect x="185" y="232" width="30" height="6" rx="3" fill="{S}"/>''')
A['storage'] = wrap(f'''<g transform="rotate(-12 200 150)"><rect x="120" y="80" width="160" height="110" rx="16" fill="{N}"/><rect x="132" y="92" width="136" height="86" rx="10" fill="{N2}"/>
<rect x="150" y="122" width="60" height="10" rx="5" fill="{R}"/><rect x="150" y="140" width="96" height="6" rx="3" fill="{S}"/><rect x="276" y="122" width="14" height="26" rx="3" fill="{S}"/></g>
<path d="M290 168c40 10 50 40 40 70" stroke="{N2}" stroke-width="6" fill="none" stroke-linecap="round"/><rect x="318" y="234" width="22" height="14" rx="3" fill="{S}"/>''')
A['security'] = wrap(f'''<rect x="95" y="70" width="150" height="100" rx="6" fill="{N}"/><rect x="103" y="78" width="134" height="84" rx="2" fill="#2E4A75"/><path d="M103 78h134v84z" fill="#24426F" opacity=".7"/>
<path d="M85 170h170l-12 30H97z" fill="{K}"/><path d="M255 190c30 0 40 30 30 50" stroke="{S}" stroke-width="6" fill="none"/>
<rect x="268" y="110" width="64" height="58" rx="10" fill="{G}"/><path d="M282 110v-16a18 18 0 0136 0v16" stroke="{N}" stroke-width="9" fill="none"/><circle cx="300" cy="134" r="7" fill="{N}"/><rect x="297" y="136" width="6" height="16" rx="3" fill="{N}"/>''')
A['network'] = wrap(f'''<rect x="70" y="140" width="260" height="56" rx="6" fill="{N}"/>''' + ''.join(f'<rect x="{88+i*24}" y="154" width="18" height="14" rx="2" fill="{N2}"/><circle cx="{97+i*24}" cy="180" r="3" fill="{["#5FBF73",G][i%3==2]}"/>' for i in range(9)) + f'''
<rect x="303" y="154" width="14" height="28" rx="2" fill="{S}"/>
''' + ''.join(f'<path d="M{97+i*48} 154C{97+i*48} 110 {150+i*20} 100 {170+i*15} 70" stroke="{[R,G,S,"#3C5A86","#5FBF73"][i]}" stroke-width="5" fill="none" stroke-linecap="round"/>' for i in range(5)) + f'''
<rect x="155" y="48" width="90" height="26" rx="13" fill="{W}" stroke="{L}"/><path d="M178 61a22 22 0 0144 0" stroke="{N}" stroke-width="4" fill="none"/><circle cx="200" cy="64" r="4" fill="{R}"/>''')
A['power'] = wrap(f'''<rect x="140" y="60" width="120" height="180" rx="10" fill="{N}"/><rect x="155" y="78" width="90" height="40" rx="4" fill="{N2}"/>
<path d="M205 84l-14 18h12l-6 12 18-20h-12z" fill="{G}"/>''' + ''.join(f'<rect x="{165+j*42}" y="{140+i*34}" width="28" height="24" rx="5" fill="{N2}"/><rect x="{173+j*42}" y="{147+i*34}" width="4" height="8" fill="{S}"/><rect x="{183+j*42}" y="{147+i*34}" width="4" height="8" fill="{S}"/>' for i in range(3) for j in range(2)) + f'''<circle cx="245" cy="70" r="4" fill="#5FBF73"/>''')
A['software'] = wrap(f'''<rect x="80" y="60" width="240" height="160" rx="10" fill="{W}" stroke="{L}" stroke-width="2"/><rect x="80" y="60" width="240" height="28" rx="10" fill="{N}"/><rect x="80" y="76" width="240" height="12" fill="{N}"/>
<circle cx="98" cy="74" r="4" fill="{R}"/><circle cx="112" cy="74" r="4" fill="{G}"/><circle cx="126" cy="74" r="4" fill="{S}"/>
<rect x="100" y="106" width="70" height="96" rx="6" fill="#EEF2F7"/><rect x="185" y="106" width="115" height="10" rx="5" fill="{S}"/><rect x="185" y="126" width="90" height="10" rx="5" fill="{L}"/><rect x="185" y="146" width="105" height="10" rx="5" fill="{L}"/>
<path d="M120 150l12 12 22-26" stroke="{N}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/><rect x="185" y="176" width="60" height="22" rx="4" fill="{R}"/>''')
A['peripherals'] = wrap(f'''<rect x="70" y="150" width="200" height="70" rx="10" fill="{N}"/>''' + ''.join(f'<rect x="{82+i*18}" y="{162+r*16}" width="14" height="11" rx="2" fill="{N2}"/>' for r in range(3) for i in range(10)) + f'''
<rect x="125" y="196" width="90" height="12" rx="3" fill="{N2}"/><path d="M300 165c0-22 40-22 40 0v40c0 22-40 22-40 0z" fill="{N}"/><path d="M320 145v30" stroke="{S}" stroke-width="3"/><rect x="317" y="168" width="6" height="14" rx="3" fill="{R}"/>
<rect x="140" y="58" width="120" height="70" rx="8" fill="{N2}"/><circle cx="200" cy="93" r="22" fill="{N}"/><circle cx="200" cy="93" r="11" fill="{G}"/><circle cx="235" cy="70" r="4" fill="{R}"/>''')
A['audio'] = wrap(f'''<path d="M130 150a70 70 0 01140 0" stroke="{N}" stroke-width="14" fill="none" stroke-linecap="round"/><rect x="108" y="140" width="46" height="80" rx="18" fill="{N}"/><rect x="246" y="140" width="46" height="80" rx="18" fill="{N}"/>
<rect x="118" y="152" width="26" height="56" rx="10" fill="{R}"/><rect x="256" y="152" width="26" height="56" rx="10" fill="{R}"/><path d="M140 210c10 30 40 34 60 30" stroke="{N2}" stroke-width="5" fill="none"/><circle cx="204" cy="240" r="7" fill="{G}"/>''')
A['mic'] = wrap(f'''<rect x="170" y="50" width="60" height="110" rx="30" fill="{N}"/>''' + ''.join(f'<rect x="182" y="{66+i*14}" width="36" height="4" rx="2" fill="{N2}"/>' for i in range(6)) + f'''
<path d="M150 130a50 50 0 00100 0" stroke="{S}" stroke-width="8" fill="none" stroke-linecap="round"/><rect x="196" y="180" width="8" height="45" fill="{S}"/><rect x="155" y="225" width="90" height="14" rx="7" fill="{N2}"/><circle cx="200" cy="170" r="4" fill="{R}"/>''')
A['speaker'] = wrap(f'''<rect x="95" y="60" width="90" height="170" rx="10" fill="{N}"/><rect x="215" y="60" width="90" height="170" rx="10" fill="{N}"/>
<circle cx="140" cy="100" r="18" fill="{N2}"/><circle cx="140" cy="100" r="7" fill="{G}"/><circle cx="140" cy="170" r="32" fill="{N2}"/><circle cx="140" cy="170" r="12" fill="{R}"/>
<circle cx="260" cy="100" r="18" fill="{N2}"/><circle cx="260" cy="100" r="7" fill="{G}"/><circle cx="260" cy="170" r="32" fill="{N2}"/><circle cx="260" cy="170" r="12" fill="{R}"/>''')
for k, v in A.items():
    open(os.path.join(OUT, k + '.svg'), 'w').write(v)
# Hero: a composite scene
hero = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 420" role="img"><rect width="560" height="420" rx="16" fill="#E8EEF5"/>'
 f'<circle cx="470" cy="70" r="120" fill="#DCE4EE"/><rect x="0" y="330" width="560" height="90" fill="#D3DCE8"/>'
 f'<rect x="60" y="40" width="330" height="200" rx="10" fill="{N}"/><rect x="72" y="52" width="306" height="176" rx="4" fill="{W}"/>'
 f'<rect x="92" y="72" width="120" height="12" rx="6" fill="{N}"/><rect x="92" y="94" width="190" height="8" rx="4" fill="{S}"/>'
 f'<path d="M95 200c40-60 80 10 120-40s70 15 120-35" stroke="{R}" stroke-width="6" fill="none" stroke-linecap="round"/>'
 f'<rect x="300" y="130" width="60" height="70" rx="4" fill="#EEF2F7"/><rect x="310" y="175" width="10" height="20" fill="{N2}"/><rect x="325" y="160" width="10" height="35" fill="{G}"/><rect x="340" y="145" width="10" height="50" fill="{R}"/>'
 f'<rect x="210" y="240" width="30" height="60" fill="{S}"/><rect x="170" y="296" width="110" height="12" rx="6" fill="{N2}"/>'
 f'<rect x="400" y="170" width="120" height="160" rx="10" fill="{N}"/><rect x="410" y="180" width="100" height="140" rx="4" fill="{N2}"/>'
 + ''.join(f'<rect x="{416+i*12}" y="{188+r*66}" width="8" height="54" rx="2" fill="{[S,G,W,S,R,S,W,S][(i+r)%8]}"/>' for r in range(2) for i in range(8)) +
 f'<circle cx="420" cy="340" r="8" fill="{N}"/><circle cx="500" cy="340" r="8" fill="{N}"/>'
 f'<path d="M40 360h200l-14 36H54z" fill="{K}"/><rect x="58" y="270" width="160" height="92" rx="6" fill="{N}"/><rect x="66" y="278" width="144" height="76" rx="2" fill="{N2}"/>'
 f'<rect x="78" y="290" width="60" height="8" rx="4" fill="{S}"/><rect x="78" y="306" width="110" height="6" rx="3" fill="#3C5A86"/><rect x="78" y="322" width="50" height="22" rx="3" fill="{R}"/>'
 f'<g transform="translate(290 268)"><circle r="42" cx="42" cy="42" fill="{W}" stroke="{G}" stroke-width="5"/><text x="42" y="40" text-anchor="middle" font-family="IBM Plex Sans,Arial" font-weight="700" font-size="22" fill="{N}">TAA</text><text x="42" y="60" text-anchor="middle" font-family="IBM Plex Sans,Arial" font-weight="600" font-size="11" fill="{R}">COMPLIANT</text></g></svg>')
open(os.path.join(OUT, 'hero.svg'), 'w').write(hero)
print(len(A) + 1, 'svgs')
