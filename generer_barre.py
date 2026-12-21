#!/usr/bin/env python3
"""Génère barre.svg : la barre de progression de l'année scolaire (académie de Montpellier, zone C).
Les dates viennent de l'API officielle de l'Éducation nationale. Aucun module à installer."""
import json, urllib.request, urllib.parse
from datetime import date, datetime, timedelta

LOCATION = "Montpellier"
API = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-calendrier-scolaire/records"
COUL = {"Toussaint": "#f59e0b", "Noël": "#ef4444", "Hiver": "#38bdf8", "Printemps": "#22c55e", "Ascension": "#a78bfa"}
EMO = {"Toussaint": "🍂", "Noël": "🎄", "Hiver": "⛷️", "Printemps": "🌸", "Ascension": "🌤️"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


KORO = """<g transform="translate({x:.1f},{y})">
<circle cx="0" cy="0" r="17" fill="#ffe14d" stroke="#1a1a2e" stroke-width="2"/>
<path d="M-12 -9 Q0 -14 12 -9 M-15 -2 Q0 -8 15 -2" stroke="#e8b800" stroke-width="1.6" fill="none"/>
<ellipse cx="-6" cy="-3" rx="3.4" ry="4.2" fill="#fff" stroke="#1a1a2e" stroke-width="1"/><circle cx="-5.5" cy="-3" r="1.4" fill="#1a1a2e"/>
<ellipse cx="6" cy="-3" rx="3.4" ry="4.2" fill="#fff" stroke="#1a1a2e" stroke-width="1"/><circle cx="6.5" cy="-3" r="1.4" fill="#1a1a2e"/>
<path d="M-10 4 Q0 17 10 4 Q0 8 -10 4 Z" fill="#1a1a2e"/>
<path d="M-6 6.5 Q0 9 6 6.5" stroke="#fff" stroke-width="1.4" fill="none"/>
<circle cx="-12" cy="3" r="2.2" fill="#fb923c" opacity=".7"/><circle cx="12" cy="3" r="2.2" fill="#fb923c" opacity=".7"/>
</g>"""

def fmt(d): return f"{d.day} {MOIS[d.month-1]}"

def jour_local(s):
    # l'API donne des dates UTC (veille 22h/23h) : on ramène au jour local
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (d + timedelta(hours=2)).date()

def nom(desc):
    for p in ("Vacances de la ", "Vacances de ", "Vacances d'", "Vacances d’", "Pont de l'", "Pont de l’"):
        if desc.startswith(p): desc = desc[len(p):]
    return desc[:1].upper() + desc[1:]

def charger(annee, prec):
    where = f'location="{LOCATION}" and (annee_scolaire="{annee}" or annee_scolaire="{prec}")'
    q = urllib.parse.urlencode({"select": "description,start_date,end_date,annee_scolaire", "order_by": "start_date", "limit": 40, "where": where})
    with urllib.request.urlopen(API + "?" + q, timeout=30) as r:
        return json.load(r)["results"]

def main():
    auj = date.today()
    an = auj.year if auj.month >= 9 or (auj.month == 8 and auj.day > 25) else auj.year - 1
    annee, prec = f"{an}-{an+1}", f"{an-1}-{an}"
    vac, vus = [], set()
    for v in charger(annee, prec):
        d, f, n = jour_local(v["start_date"]), jour_local(v["end_date"]), nom(v["description"])
        if (n, d) in vus: continue
        vus.add((n, d)); vac.append((n, d, f, v["annee_scolaire"]))
    debut = next((f for n, d, f, a in vac if n == "Été" and a == prec), date(an, 9, 1))
    fin = next((d for n, d, f, a in vac if n == "Été" and a == annee), date(an+1, 7, 4))
    total = (fin - debut).days
    pos = min(1, max(0, (auj - debut).days / total))
    courantes = [(n, d, f) for n, d, f, a in vac if n != "Été" and f > debut and d < fin]

    # message
    en_cours = next(((n, d, f) for n, d, f in courantes if d <= auj < f), None)
    if auj < debut: msg = f"☀️ Grandes vacances ! Rentrée le {fmt(debut)}."
    elif auj >= fin: msg = "🎉 L’année est finie, bonnes vacances d’été !"
    elif en_cours:
        n, d, f = en_cours
        msg = f"{EMO.get(n,'🏖️')} Bonnes vacances ! Retour en classe le {fmt(f)} (dans {(f-auj).days} jours)."
    else:
        proch = sorted([c for c in courantes if c[1] > auj], key=lambda c: c[1])
        if proch: nb, cible = (proch[0][1]-auj).days, f"les vacances ({proch[0][0]})"
        else: nb, cible = (fin-auj).days, "les grandes vacances"
        msg = f"📚 Plus que {nb} jour{'s' if nb > 1 else ''} avant {cible} !"

    W, X0, XW, Y = 860, 30, 800, 92
    seg, leg = "", ""
    lx, ly = 30, 150
    items = []
    for n, d, f in courantes:
        c = COUL.get(n, "#f472b6")
        g = max(0, (d - debut).days / total) * XW
        w = max(8, ((min(f, fin) - max(d, debut)).days) / total * XW)
        seg += f'<rect x="{X0+g:.1f}" y="{Y}" width="{w:.1f}" height="26" fill="{c}"/>'
        items.append((c, f"{EMO.get(n,'🏖️')} {n}"))
    # drapeau DNB (24-25 juin)
    pdnb = (date(an+1, 6, 24) - debut).days / total * XW
    seg += f'<rect x="{X0+pdnb:.1f}" y="{Y}" width="10" height="26" fill="#dc2626"/>'
    flag = f'<text x="{X0+pdnb:.1f}" y="{Y-4}" font-size="22">🚩</text>'
    items.append(("#dc2626", "🚩 DNB · 24-25 juin"))
    for c, txt in items:
        lw = 34 + len(txt) * 7
        leg += (f'<rect x="{lx}" y="{ly-15}" width="{lw}" height="22" rx="11" fill="#fff" stroke="{c}"/>'
                f'<circle cx="{lx+12}" cy="{ly-4}" r="5" fill="{c}"/><text x="{lx+23}" y="{ly}" font-size="12.5">{txt}</text>')
        lx += lw + 8
    H = ly + 40
    px = X0 + pos * XW
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" font-family="system-ui,-apple-system,Segoe UI,sans-serif" fill="#1a1a2e">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#34d399"/><stop offset=".6" stop-color="#2563eb"/><stop offset="1" stop-color="#a855f7"/></linearGradient>
<clipPath id="c"><rect x="{X0}" y="{Y}" width="{XW}" height="26" rx="13"/></clipPath></defs>
<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="14" fill="#f0fdf4" stroke="#1a1a2e" stroke-width="2"/>
<text x="30" y="38" font-size="20" font-weight="700">🎒 Où en est-on dans l’année ?</text>
<text x="{W-30}" y="38" font-size="14" font-weight="700" fill="#047857" text-anchor="end">{round(pos*100)} % de l’année faite</text>
<text x="30" y="64" font-size="15.5">{msg}</text>
<rect x="{X0}" y="{Y}" width="{XW}" height="26" rx="13" fill="#e2e8f0"/>
<g clip-path="url(#c)">{seg}<rect x="{X0}" y="{Y}" width="{pos*XW:.1f}" height="26" fill="url(#g)" opacity=".88"/></g>
<rect x="{X0}" y="{Y}" width="{XW}" height="26" rx="13" fill="none" stroke="#1a1a2e" stroke-width="2"/>
{flag}{KORO.format(x=px, y=Y-4)}
{leg}
<text x="30" y="{H-12}" font-size="11" font-style="italic" fill="#64748b">Calendrier officiel — académie de {LOCATION} (zone C) · mis à jour le {fmt(auj)}</text>
</svg>'''
    open("barre.svg", "w", encoding="utf-8").write(svg)

    # Version HTML simple (sans JavaScript) pour WordPress : bloc "HTML personnalisé"
    segs, chips = "", ""
    for n, d, f in courantes:
        c = COUL.get(n, "#f472b6")
        g = max(0, (d - debut).days / total) * 100
        w = max(1.2, ((min(f, fin) - max(d, debut)).days) / total * 100)
        segs += f'<div title="{n}" style="position:absolute;top:0;height:100%;left:{g:.2f}%;width:{w:.2f}%;background-color:{c};"></div>'
        chips += (f'<span style="background:#fff;border:1px solid {c};border-radius:999px;padding:2px 8px;white-space:nowrap;">'
                  f'<span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{c};margin-right:5px;"></span>'
                  f'{EMO.get(n,"🏖️")} {n}</span>')
    # drapeau DNB (24-25 juin)
    dnb = date(an+1, 6, 24)
    pd_ = (dnb - debut).days / total * 100
    segs += f'<div title="DNB" style="position:absolute;top:0;height:100%;left:{pd_:.2f}%;width:1.2%;background-color:#dc2626;"></div>'
    flag = f'<div style="position:absolute;top:-19px;left:{pd_:.2f}%;font-size:22px;line-height:1;">🚩</div>'
    chips += '<span style="background:#fff;border:1px solid #dc2626;border-radius:999px;padding:2px 8px;white-space:nowrap;">🚩 DNB · 24-25 juin</span>'
    p = pos * 100
    html = f'''<!-- wp:group {{"align":"wide","layout":{{"type":"default"}}}} -->
<div class="wp-block-group alignwide"><!-- wp:html -->
<div style="margin:24px 0 20px;padding:18px 22px;border:2px solid #1a1a2e;border-radius:12px;background:#f0fdf4;color:#1a1a2e;box-sizing:border-box;">
<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;align-items:baseline;"><strong style="font-size:19px;">🎒 Où en est-on dans l’année ?</strong><span style="font-size:14px;font-weight:700;color:#047857;">{round(p)} % de l’année faite</span></div>
<div style="margin:6px 0 30px;font-size:15px;">{msg}</div>
<div style="position:relative;height:26px;border-radius:13px;background:#e2e8f0;border:2px solid #1a1a2e;">
<div style="position:absolute;left:0;top:0;height:100%;width:{p:.2f}%;background-color:#34d399;border-radius:11px 0 0 11px;"></div>{segs}
<div style="position:absolute;top:-17px;left:{p:.2f}%;font-size:28px;transform:translateX(-50%);">🎒</div>
{flag}
</div>
<div style="display:flex;flex-wrap:nowrap;gap:6px;margin-top:14px;font-size:12px;">{chips}</div>
<div style="margin-top:8px;font-size:11.5px;color:#64748b;font-style:italic;">Calendrier officiel — académie de {LOCATION} (zone C) · mis à jour le {fmt(auj)}</div>
</div>
<!-- /wp:html --></div>
<!-- /wp:group -->'''
    open("barre-wordpress.html", "w", encoding="utf-8").write(html)
    print(msg, f"({round(pos*100)} %)")

main()
