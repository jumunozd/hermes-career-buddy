#!/usr/bin/env python3
"""
keyword_check.py - Las keywords del aviso tienen que aparecer literales, y cada una
respaldada por un hecho de facts/.

Un reclutador y un ATS buscan las PALABRAS DEL AVISO, no las de facts/. Por eso el
CV usa el vocabulario del aviso. Cuando la palabra del aviso no es la de facts/, se
permite como sinonimo, pero solo si el hecho de origen queda registrado y existe
literal en facts/ (rules/cv.md, "Keywords del aviso y sinonimos").

Uso:
    python3 build/keyword_check.py out/<carpeta>    # lee targets.yaml, CV y carta
    python3 build/keyword_check.py --selftest       # demuestra que detecta cada fallo

Bloque `keywords` de targets.yaml (lo escribe la Pasada 1):
    keywords:
      - keyword: "KPIs"                 # palabras TEXTUALES del aviso
        weight: 3                       # 3 criterio central, 2 deber, 1 deseable
        status: cv                      # cv | letter | demonstrated | gap | excluded
        match: ["KPI"]                  # opcional. Formas que cuentan como aparicion literal
        evidence: [ecyt_database_dashboards]
        synonym_of: "dashboard of monthly sales, average margin"   # si la keyword no esta en el hecho
        kind: tool                      # opcional. Herramienta: nunca por sinonimo
        reason: "..."                   # obligatorio para gap y excluded

Estados:
    cv            aparece literal en el CV. Evidencia verificada y elegida para el aviso.
    letter        aparece literal en la carta. Evidencia verificada.
    demonstrated  habilidad blanda que se prueba con hechos, no con la etiqueta.
    gap           sin evidencia defendible. Va en la carta como gap o queda fuera.
    excluded      fuera a proposito, con motivo.

Fallos (bloquean la entrega):
    MISSING   keyword `cv` o `letter` que no aparece literal en su documento
    EVIDENCE  keyword sin evidencia, o con un id inexistente, no verificado o no elegido
    SYNONYM   keyword que no esta en el hecho y no declara `synonym_of`, o `synonym_of`
              que no existe literal en el hecho citado
    TOOL      herramienta (`kind: tool`) cubierta por sinonimo: tiene que estar literal en facts/
    TITLE     keyword que es un cargo prohibido en facts/roles.yaml
    REASON    gap o excluded sin motivo
    SCHEMA    falta el bloque keywords, o un estado desconocido
    HIGHLIGHT texto en **negrita** en una vineta o el Summary que no es una keyword `cv`
    CENTRAL   (P-17) keyword de peso 3 en `demonstrated`: va literal en CV o carta, o es `gap`/`excluded`
              con motivo. `demonstrated` queda para pesos 1-2 y habilidades blandas (SOFT_SKILLS)
    WEIGHT    (P-17) el aviso guardado repite el termino 2+ veces o lo pregunta en screening y
              targets.yaml le da peso menor que 3
Avisos:
    ASK       (P-17) keyword de peso 3 respaldada solo por `synonym_of` sin una pregunta al usuario en
              missing-fact-requests.json (campo `keyword` o el termino en `claim_needed`)
Escribe out/<carpeta>/keyword-log.md con el estado de cada keyword.
"""
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Falta PyYAML:  pip3 install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from candidate import FACTS, NAME, NAME_NEVER, CV_STEM  # noqa: E402  private/ facts (see candidate.py)

# P-17 (the user, 2026-12-04): central words of the ad reach the documents, or the user is asked.
SOFT_SKILLS = ("communication", "teamwork", "team player", "initiative", "attitude", "proactive", "organisational",
               "organizational", "time management", "problem solving", "problem-solving", "adaptab", "attention to detail",
               "work ethic", "interpersonal", "self-motivated", "motivated", "flexib", "reliab", "positive", "bubbly",
               "willingness to learn", "independently", "resilien", "integrity", "enthusias", "prioritis", "prioritiz")


def p17_flags():
    """config/system.yaml `keywords:` switches (rollback without code): central_literal, weight_from_ad,
    ask_weak_cover. Missing file or key -> on."""
    try:
        cfg = yaml.safe_load((ROOT.parent / "config" / "system.yaml").read_text(encoding="utf-8")) or {}
    except OSError:
        cfg = {}
    k = cfg.get("keywords") or {}
    return {f: bool(k.get(f, True)) for f in ("central_literal", "weight_from_ad", "ask_weak_cover")}


def is_soft(kw):
    n = norm(kw)
    return any(norm(s) in n for s in SOFT_SKILLS)


def count_in(term, text):
    return len(re.findall(r"(?<![a-z0-9])" + re.escape(norm(term)), norm(text)))


def ad_sources(folder):
    """(ad text, screening questions) for a version folder <private>/applications/<opp>/<prep>/<vN>.
    The ad: targets.yaml `ad_source`, else <vN>/ad.txt, else state/ads/<opp>.txt or offer-<opp>.txt."""
    priv = FACTS.parent
    opp = folder.parent.parent.name if folder.parent.parent != folder.parent else folder.name
    cands = []
    try:
        T = yaml.safe_load((folder / "targets.yaml").read_text(encoding="utf-8")) or {}
        if T.get("ad_source"):
            src = Path(str(T["ad_source"]))
            cands.append(src if src.is_absolute() else priv / src)
    except OSError:
        pass
    cands += [folder / "ad.txt", priv / "state" / "ads" / f"{opp}.txt", priv / "state" / "ads" / f"offer-{opp}.txt"]
    ad = next((c.read_text(encoding="utf-8", errors="replace") for c in cands if c.is_file()), "")
    qs = []
    sp = folder / "screening-responses.json"
    if sp.exists():
        try:
            qs = [a.get("question", "") for a in json.loads(sp.read_text(encoding="utf-8")).get("answers", [])]
        except (ValueError, AttributeError):
            qs = []
    return ad, qs


def asked_keywords(folder):
    mp = folder / "missing-fact-requests.json"
    if not mp.exists():
        return []
    try:
        d = json.loads(mp.read_text(encoding="utf-8"))
    except ValueError:
        return []
    reqs = d if isinstance(d, list) else d.get("requests", [])
    return [" ".join(str(r.get(f, "")) for f in ("keyword", "claim_needed")) for r in reqs if isinstance(r, dict)]


def p17_check(keywords, cv, letter, facts, ad="", questions=(), asked=(), flags=None):
    """P-17 checks. Returns (fails, warns)."""
    flags = flags or {"central_literal": True, "weight_from_ad": True, "ask_weak_cover": True}
    fails, warns = [], []
    for k in keywords or []:
        kw, st, w = k.get("keyword", ""), k.get("status"), k.get("weight", 1)
        forms = k.get("match") or [kw]
        if flags["weight_from_ad"] and (ad or questions):
            n = max(count_in(f, ad) for f in forms) if ad else 0
            in_q = any(appears(f, q) for f in forms for q in questions)
            if (n >= 2 or in_q) and (w or 1) < 3:
                why = f"{n} veces en el aviso" + (" y en una pregunta de screening" if in_q else "")
                fails.append(("WEIGHT", f"'{kw}': {why}; es criterio central, peso 3 (targets.yaml dice {w})."))
                w = 3
        if (w or 1) < 3:
            continue
        if flags["central_literal"] and st == "demonstrated" and not is_soft(kw):
            fails.append(("CENTRAL", f"'{kw}' es central (peso 3) y no va en el CV ni en la carta: ponla literal "
                                     f"(`cv`/`letter`) con un hecho, o `gap` con motivo. Si el respaldo es debil, "
                                     f"pregunta al usuario (missing-fact request)."))
        if flags["ask_weak_cover"] and st in ("cv", "letter", "demonstrated") and k.get("synonym_of"):
            ids = k.get("evidence") or []
            known = [facts[i]["text"] for i in ids if i in facts]
            literal = any(appears(f, t) for f in forms for t in known)
            if not literal and not any(appears(f, a) for f in forms for a in asked) and not is_soft(kw):
                warns.append(f"ASK: '{kw}' (peso 3) solo se respalda por sinonimo ('{k.get('synonym_of')[:60]}'); "
                             f"agrega una pregunta si/no al usuario en missing-fact-requests.json (campo `keyword`).")
    return fails, warns
STATES = {"cv", "letter", "demonstrated", "gap", "excluded"}
NEEDS_EVIDENCE = {"cv", "letter", "demonstrated"}
MIN_KEYWORDS = 15


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[-*_]", " ", s.lower())).strip()


def appears(term, text):
    """Aparicion literal, sin distinguir mayusculas. Admite plural al final (KPI -> KPIs)."""
    return re.search(r"(?<![a-z0-9])" + re.escape(norm(term)), norm(text)) is not None


def strings(node):
    """Todo el texto de un item de facts/: claim y campos de wording confirmados."""
    if isinstance(node, str):
        return [node]
    if isinstance(node, dict):
        return [s for v in node.values() for s in strings(v)]
    if isinstance(node, list):
        return [s for v in node for s in strings(v)]
    return []


def load_facts():
    ev = yaml.safe_load((FACTS / "evidence.yaml").read_text(encoding="utf-8"))["evidence"]
    cr = yaml.safe_load((FACTS / "credentials.yaml").read_text(encoding="utf-8"))["credentials"]
    rd = yaml.safe_load((FACTS / "roles.yaml").read_text(encoding="utf-8"))
    facts = {e["id"]: {"status": e.get("status"), "text": " ".join(strings(e))} for e in ev}
    for c in cr:
        facts[c["id"]] = {"status": "verified", "text": " ".join(strings(c))}
    banned = [t for r in rd["roles"] for t in r.get("banned_titles", [])]
    return facts, banned


def check(keywords, cv, letter, facts, selected, banned, bolds=()):
    """Devuelve (fallos, avisos, filas del log). `bolds`: lo resaltado en vinetas y Summary."""
    fails, warns, rows = [], [], []
    cv_forms = [f for k in keywords or [] if k.get("status") == "cv" for f in (k.get("match") or [k.get("keyword", "")])]
    for b in bolds:
        if not any(appears(f, b) for f in cv_forms):
            fails.append(("HIGHLIGHT", f"'{b}' esta resaltado y no es una keyword `cv` del aviso: "
                                       f"la negrita es solo para keywords."))
    if not keywords:
        return [("SCHEMA", "targets.yaml no tiene bloque `keywords`: la Pasada 1 lo exige.")], [], []
    if len(keywords) < MIN_KEYWORDS:
        warns.append(f"solo {len(keywords)} keywords; la Pasada 1 pide de {MIN_KEYWORDS} a 25.")
    for k in keywords:
        kw, st = k.get("keyword", ""), k.get("status")
        ids = k.get("evidence") or []
        forms = k.get("match") or [kw]
        where = ""
        if st not in STATES:
            fails.append(("SCHEMA", f"'{kw}': estado '{st}' desconocido ({', '.join(sorted(STATES))})."))
            continue
        if any(appears(b, kw) or appears(kw, b) for b in banned):
            fails.append(("TITLE", f"'{kw}' es un cargo prohibido en facts/roles.yaml."))
        if st in ("gap", "excluded"):
            if not k.get("reason"):
                fails.append(("REASON", f"'{kw}' esta en {st} sin `reason`."))
            rows.append((k, st, "-", k.get("reason", "")))
            continue

        if not ids:
            fails.append(("EVIDENCE", f"'{kw}' ({st}) no cita `evidence` de facts/."))
        for i in ids:
            if i not in facts:
                fails.append(("EVIDENCE", f"'{kw}': '{i}' no existe en facts/."))
            elif facts[i]["status"] != "verified":
                fails.append(("EVIDENCE", f"'{kw}': '{i}' esta en estado {facts[i]['status']}, no verified."))
            elif st == "cv" and selected and i in selected["all"] and i not in selected["ev_ids"]:
                fails.append(("EVIDENCE", f"'{kw}': '{i}' no lo eligio select_evidence.py; el CV no lo muestra."))

        # Sinonimo: la keyword del aviso puede reemplazar al wording de facts/ si el
        # hecho de origen queda citado y existe literal en el item.
        known = [facts[i]["text"] for i in ids if i in facts]
        literal = any(appears(f, t) for f in forms for t in known)
        syn = k.get("synonym_of")
        if known and not literal:
            if k.get("kind") == "tool":
                fails.append(("TOOL", f"'{kw}' es una herramienta y no esta literal en {ids}: "
                                       f"una herramienta nunca se cubre por sinonimo."))
            elif not syn:
                fails.append(("SYNONYM", f"'{kw}' no esta en {ids}: declarar `synonym_of` con el wording de facts/."))
            elif not any(appears(syn, t) for t in known):
                fails.append(("SYNONYM", f"'{kw}': synonym_of '{syn}' no existe literal en {ids}."))

        if st == "cv":
            where = "CV" if any(appears(f, cv) for f in forms) else ""
            if not where:
                fails.append(("MISSING", f"'{kw}' esta marcada `cv` y no aparece literal en el CV."))
            elif k.get("weight", 1) >= 3 and letter and not any(appears(f, letter) for f in forms):
                warns.append(f"'{kw}' es criterio central y no aparece en la carta.")
        elif st == "letter":
            where = "carta" if any(appears(f, letter) for f in forms) else ""
            if not where:
                fails.append(("MISSING", f"'{kw}' esta marcada `letter` y no aparece literal en la carta."
                              if letter else f"'{kw}' esta marcada `letter` pero el plan no tiene carta: usa `cv` o `demonstrated`."))
            if k.get("weight", 1) >= 3:
                warns.append(f"'{kw}' es criterio central y solo va en la carta.")
        else:
            where = "hechos"
        via = f"sinonimo de \"{syn}\"" if syn and not literal else "literal en facts/"
        rows.append((k, st, where or "FALTA", f"{', '.join(ids)} ({via})"))
    return fails, warns, rows


def write_log(folder, title, rows, fails):
    lines = [f"# Keyword log: {title}", "",
             "Generado por build/keyword_check.py. Keywords textuales del aviso, con el hecho que las respalda.", "",
             "| # | Keyword (aviso) | Peso | Estado | Donde | Respaldo o motivo |", "|---|---|---|---|---|---|"]
    for n, (k, st, where, why) in enumerate(rows, 1):
        lines.append(f"| {n} | {k.get('keyword')} | {k.get('weight', '')} | {st} | {where} | {why} |")
    cov = [k for k, st, *_ in rows if st == "cv"]
    lines += ["", f"En el CV: {len(cov)} de {len(rows)} keywords. Fallos: {len(fails)}."]
    (folder / "keyword-log.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def check_folder(folder):
    T = yaml.safe_load((folder / "targets.yaml").read_text(encoding="utf-8"))
    cv = (folder / f"{CV_STEM}.md").read_text(encoding="utf-8")
    lp = folder / "cover-letter.md"
    letter = lp.read_text(encoding="utf-8") if lp.exists() else ""
    sel = None
    sp = folder / "selection.json"
    if sp.exists():
        # Solo se exige seleccion a los logros de evidence.yaml; las credenciales no compiten por cupo.
        S = json.loads(sp.read_text(encoding="utf-8"))
        ev = yaml.safe_load((FACTS / "evidence.yaml").read_text(encoding="utf-8"))["evidence"]
        sel = {"ev_ids": {i for u in S["units"] for i in u["ids"]}, "all": {e["id"] for e in ev}}
    bolds = []
    cp = folder / "content.json"
    if cp.exists():
        C = json.loads(cp.read_text(encoding="utf-8"))
        texts = [C.get("professional_summary", "")] + [b["text"] for r in C["experience"] for b in r["bullets"]]
        bolds = [m for t in texts for m in re.findall(r"\*\*(.+?)\*\*", t)]
    facts, banned = load_facts()
    fails, warns, rows = check(T.get("keywords"), cv, letter, facts, sel, banned, bolds)
    ad, qs = ad_sources(folder)
    flags = p17_flags()
    if flags["weight_from_ad"] and not ad and not qs:
        warns.append("P-17: no hay aviso guardado (state/ads/<opp>.txt, ad.txt o `ad_source`): peso no verificado.")
    f17, w17 = p17_check(T.get("keywords"), cv, letter, facts, ad, qs, asked_keywords(folder), flags)
    fails += f17
    warns += w17
    write_log(folder, T.get("application", folder.name), rows, fails)
    asks = [w for w in warns if w.startswith("ASK")]
    if asks:
        with (folder / "keyword-log.md").open("a", encoding="utf-8") as fh:
            fh.write("\n## Preguntas al usuario (P-17)\n\n" + "\n".join(f"- {a}" for a in asks) + "\n")
    for w in warns:
        print(f"[WARN KEYWORDS] {w}")
    for code, msg in fails:
        print(f"[FAIL {code}] {msg}")
    n_cv = sum(1 for _, st, *_ in rows if st == "cv")
    print(f"KEYWORDS: {n_cv} de {len(rows)} en el CV, {len(fails)} fallos. Log: {folder / 'keyword-log.md'}")
    return not fails


# ---------------------------------------------------------------- selftest

def selftest():
    facts = {
        "dash": {"status": "verified", "text": "initiated a dashboard of monthly sales, average margin and import cost"},
        "log": {"status": "verified", "text": "a signed daily traceability log"},
        "cert": {"status": "verified", "text": "Google Data Analytics skills: SQL, Tableau"},
        "pend": {"status": "needs_evaluation", "text": "something unverified"},
    }
    sel = {"ev_ids": {"dash", "log", "pend"}, "all": {"dash", "log", "pend"}}
    banned = ["Restaurant Manager"]
    cv = "KPI dashboard of monthly sales. Audit trail records. Google Data Analytics (SQL)."
    letter = "I prepared monthly figures."
    ok_kw = [
        {"keyword": "KPIs", "weight": 3, "status": "cv", "match": ["KPI"], "evidence": ["dash"],
         "synonym_of": "dashboard of monthly sales"},
        {"keyword": "audit", "weight": 2, "status": "cv", "evidence": ["log"], "synonym_of": "traceability log"},
        {"keyword": "SQL", "weight": 2, "status": "cv", "kind": "tool", "evidence": ["cert"]},
        {"keyword": "project accounting", "weight": 2, "status": "gap", "reason": "sin evidencia"},
    ]
    planted = {
        "MISSING": {"keyword": "insights", "status": "cv", "evidence": ["dash"], "synonym_of": "monthly sales"},
        "EVIDENCE": {"keyword": "dashboard", "status": "cv", "evidence": ["pend"]},
        "SYNONYM": {"keyword": "audit", "status": "cv", "evidence": ["log"]},
        "TOOL": {"keyword": "Tableau", "status": "cv", "kind": "tool", "evidence": ["dash"], "synonym_of": "dashboard"},
        "TITLE": {"keyword": "Restaurant Manager", "status": "gap", "reason": "x"},
        "REASON": {"keyword": "energy sector", "status": "gap"},
        "SCHEMA": {"keyword": "x", "status": "maybe"},
    }
    good = True
    f, _, _ = check(ok_kw, cv, letter, facts, sel, banned)
    print(f"  {'OK ' if not f else 'MAL'} limpio    -> {[c for c, _ in f] or 'sin fallos'}")
    good &= not f
    # un synonym_of que no existe en el hecho
    bad_syn = dict(ok_kw[1], synonym_of="formal audit programme")
    f, _, _ = check([bad_syn], cv, letter, facts, sel, banned)
    hit = any(c == "SYNONYM" for c, _ in f)
    print(f"  {'OK ' if hit else 'MAL'} SYNONYM   plantado (synonym_of inventado) -> detectado: {[c for c, _ in f]}")
    good &= hit
    f, _, _ = check(ok_kw, cv, letter, facts, sel, banned, ["KPI dashboard", "self-starter"])
    hit = [c for c, _ in f] == ["HIGHLIGHT"]
    print(f"  {'OK ' if hit else 'MAL'} HIGHLIGHT plantado (negrita que no es keyword) -> detectado: {[c for c, _ in f]}")
    good &= hit
    for code, kw in planted.items():
        f, _, _ = check([kw], cv, letter, facts, sel, banned)
        hit = any(c == code for c, _ in f)
        print(f"  {'OK ' if hit else 'MAL'} {code:<9} plantado -> detectado: {[c for c, _ in f]}")
        good &= hit
    # P-17
    f17, _ = p17_check([{"keyword": "SOP", "weight": 3, "status": "demonstrated", "evidence": ["log"],
                         "synonym_of": "traceability log"}], cv, letter, facts)
    hit = [c for c, _ in f17] == ["CENTRAL"]
    print(f"  {'OK ' if hit else 'MAL'} CENTRAL   plantado (peso 3 demonstrated) -> detectado: {[c for c, _ in f17]}")
    good &= hit
    f17, _ = p17_check([{"keyword": "communication", "weight": 3, "status": "demonstrated", "evidence": ["log"]}],
                       cv, letter, facts)
    print(f"  {'OK ' if not f17 else 'MAL'} CENTRAL   blanda permitida -> {[c for c, _ in f17] or 'sin fallos'}")
    good &= not f17
    f17, _ = p17_check([{"keyword": "SOP", "weight": 1, "status": "gap", "reason": "x"}], cv, letter, facts,
                       ad="Follow SOP. Audit SOP's weekly.")
    hit = [c for c, _ in f17] == ["WEIGHT"]
    print(f"  {'OK ' if hit else 'MAL'} WEIGHT    plantado (repetido, peso 1) -> detectado: {[c for c, _ in f17]}")
    good &= hit
    _, w17 = p17_check([ok_kw[0]], cv, letter, facts)
    hit = any(w.startswith("ASK") for w in w17)
    print(f"  {'OK ' if hit else 'MAL'} ASK       plantado (sinonimo sin pregunta) -> {bool(hit)}")
    good &= hit
    _, w17 = p17_check([ok_kw[0]], cv, letter, facts, asked=["KPIs: did you track KPIs?"])
    print(f"  {'OK ' if not w17 else 'MAL'} ASK       con pregunta -> {w17 or 'sin avisos'}")
    good &= not w17
    return good


def main():
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(0 if check_folder(Path(sys.argv[1]).resolve()) else 1)


if __name__ == "__main__":
    main()
