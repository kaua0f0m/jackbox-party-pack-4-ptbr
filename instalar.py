# -*- coding: utf-8 -*-
"""Instalador da traducao PT-BR do The Jackbox Party Pack 4.

Uso:
  python instalar.py                       menu interativo
  python instalar.py --instalar            instala (acha o jogo sozinho na Steam)
  python instalar.py --desinstalar         restaura os arquivos originais
  python instalar.py --reinstalar          restaura os originais e instala de novo
  python instalar.py --pasta "C:\\...\\The Jackbox Party Pack 4" --instalar

Como funciona: o instalador le os textos do SEU jogo, troca pelos da traducao (tabelas em files/) e grava de volta.
Os itens de conteudo traduzidos ficam SEM VOZ (a narracao em ingles contradiria o texto em portugues).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys

GAME_DIR_NAME = "The Jackbox Party Pack 4"
BACKUP_DIR_NAME = "_backup_ptbr"
MARKER = "instalado.txt"
ADDED = "arquivos_novos.txt"
G = "games/"
GAMES = ["Fibbage3", "SurviveTheInternet", "MonsterMingle", "Bracketeering", "Overdrawn", "Picker"]
KEEP = {"LANGUAGE_NAME"}
SETS = ["ui", "fib_short", "fib_special", "fib_final", "tmi", "sti_prompt", "sti_photo", "sti_gag", "mm", "brk", "cd"]
MUTE = True                              # itens traduzidos ficam sem voz (Has*Audio=false)
SEP = "\u00a6"                           # separador id|texto das chaves por item (CorrectText/Suggestions/AlternateSpellings)
PERITEM = {"CorrectText", "Suggestions", "AlternateSpellings"}


def base_dir():
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


FILES_DIR = os.path.join(base_dir(), "files")

ALLLEAF = {"hint", "powerpopup", "epitaph"}
FT = {"category", "personal"}
MM = {"name", "shortDescription", "description", "selfDescription", "answer", "question", "word", "sponsor"} | ALLLEAF
STIP = {"text"}
GAGS = {"text", "title", "windowTitle", "from", "responseText", "twistText", "twistPlaceholder", "belowBlackBox", "suffix"}
RULES = {
    "fibbageshortie": ("fib_short", FT), "fibbagespecial": ("fib_special", FT), "finalfibbage": ("fib_final", FT), "tmishortie": ("tmi", FT),
    "STIPrompt": ("sti_prompt", STIP), "STIJobPrompt": ("sti_prompt", STIP), "STIStorePrompt": ("sti_prompt", STIP),
    "STIPhotoPrompt": ("sti_photo", STIP),
    "STIAddressBarGag": ("sti_gag", {"url"}),
    **{n: ("sti_gag", GAGS) for n in ("STIDesktopFolderName", "STIMessengerGag", "STIName", "STIStickyNoteGag", "STIWarningGag",
                                      "STITheme", "STIFinalRoundTheme", "STIThemeIntro", "STITwist")},
    **{n: ("mm", MM) for n in ("MMMonster", "MMMonsterAudienceAnswer", "MMMonsterAudienceQuestion", "MMMonsterNpc", "MMMonsterNpcAnswer",
                              "MMSecretWords", "MMSponsors")},
    "BRKPrompt": ("brk", {"category", "text"}),
    "CivicDoodleMapJokes": ("cd", {"LocationName0", "LocationName1", "LocationName2", "LocationName3"}), "CivicDoodleFinal": ("cd", set()),
}
FIBF = {"Category", "CorrectText", "QuestionText", "PersonalQuestionText", "Suggestions", "AlternateSpellings", "KeywordResponse",
        "SocialMediaDate", "SocialMediaName"}
DFIELDS = {"fibbageshortie": FIBF, "fibbagespecial": FIBF, "finalfibbage": FIBF, "tmishortie": FIBF, "CivicDoodleFinal": {"DisplayText"}}
CRED_HTML = re.compile(r"(<font [^>]*>)([^<]+)(</font>)")


# ---------------------------------------------------------------- busca na Steam
def steam_roots():
    roots = []
    try:
        import winreg
        for hive, key, val in (
            (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam", "InstallPath"),
        ):
            try:
                with winreg.OpenKey(hive, key) as k:
                    roots.append(winreg.QueryValueEx(k, val)[0])
            except OSError:
                pass
    except ImportError:
        pass
    roots += [r"C:\Program Files (x86)\Steam", r"C:\Program Files\Steam"]
    out = []
    for r in roots:
        r = os.path.normpath(r)
        if os.path.isdir(r) and r.lower() not in [o.lower() for o in out]:
            out.append(r)
    return out


def library_folders():
    libs = []
    for root in steam_roots():
        libs.append(root)
        vdf = os.path.join(root, "steamapps", "libraryfolders.vdf")
        try:
            with open(vdf, encoding="utf-8", errors="replace") as f:
                txt = f.read()
        except OSError:
            continue
        for m in re.finditer(r'"path"\s+"([^"]+)"', txt):
            libs.append(m.group(1).replace("\\\\", "\\"))
    seen, out = set(), []
    for l in libs:
        l = os.path.normpath(l)
        if l.lower() not in seen:
            seen.add(l.lower())
            out.append(l)
    return out


def is_game_dir(p):
    return os.path.isdir(os.path.join(p, "games", "Fibbage3")) and os.path.isdir(os.path.join(p, "games", "SurviveTheInternet"))


def find_in_steam(name, test):
    for lib in library_folders():
        p = os.path.join(lib, "steamapps", "common", name)
        if test(p):
            return p
    return None


# ---------------------------------------------------------------- utilitarios
def rd(p):
    with open(p, "rb") as f:
        return json.loads(f.read().decode("utf-8-sig"))


def raw(p):
    with open(p, "rb") as f:
        return f.read()


def dump_like(j, like):
    """serializa no mesmo formato do arquivo original (BOM, \\u, indentacao, quebra de linha final)"""
    r = raw(like)
    asc = b"\\u" in r
    ind = 4 if re.search(rb"\n {2,}\S", r) else None
    s = json.dumps(j, ensure_ascii=asc, indent=ind, separators=(",", ": ") if ind else (",", ":"))
    if r.rstrip(b" \t").endswith(b"\n"):
        s += "\n"
    return (b"\xef\xbb\xbf" if r[:3] == b"\xef\xbb\xbf" else b"") + s.encode("utf-8")


def need(s):
    return isinstance(s, str) and (re.search(r"[A-Za-z]", s) is not None or re.fullmatch(r"\$[\d,\.]+", s.strip()) is not None) \
        and s.strip().lower() not in ("none", "null", "true", "false")


def h(x):
    return hashlib.sha1(x.encode("utf-8")).hexdigest()[:14]


def load_table(fn):
    p = os.path.join(FILES_DIR, fn)
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return {k: v for k, v in json.load(f).items() if v}


class Tabelas:
    """traducoes indexadas pelo hash do texto original (o repositorio nao guarda o texto em ingles).
    Valor 1 = a traducao e igual ao original. 'base' + 'over': tabela global com a de contexto por cima."""

    def __init__(self, base=None, over=None):
        if base is None:
            base = {}
            for name in SETS:
                for k, v in load_table(f"tr_{name}.json").items():
                    base.setdefault(k, v)
        self.d = base if not over else {**base, **over}

    def get(self, x):
        v = self.d.get(h(x))
        return x if v == 1 else v


ITEM = [None]                           # id do item de data.jet em processamento


def ik(k, v):
    return f"{ITEM[0]}{SEP}{v}" if k in PERITEM and ITEM[0] else v


class Apply:
    def __init__(self, tr):
        self.tr = tr

    def one(self, v, k):
        return self.tr.get(ik(k, v)) or v


def walk(o, fields, f, key=None, leaf=False):
    if isinstance(o, dict):
        return {k: walk(v, fields, f, k, leaf or k in ALLLEAF) for k, v in o.items()}
    if isinstance(o, list):
        return [walk(v, fields, f, key, leaf) for v in o]
    if isinstance(o, str) and (leaf or key in fields) and need(o):
        return f.one(o, key)
    return o


AUD = re.compile(r"^((?:\[[^\]]*\])*)")


def datajet(j, f, dname):
    fl_ok = DFIELDS.get(dname, set())
    fields = j.get("fields", [])
    qt = None
    for fl in fields:
        n = fl.get("n", "")
        if fl.get("t") == "S" and n in fl_ok and need(fl.get("v")):
            fl["v"] = f.one(fl["v"], n)
            if n == "QuestionText":
                qt = fl["v"]
    for fl in fields:                    # transcricao da fala da pergunta = QuestionText traduzido (a voz fica muda)
        if fl.get("t") == "A" and fl.get("n") == "QuestionAudio" and qt and isinstance(fl.get("s"), str):
            pre = AUD.match(fl["s"]).group(1)
            if need(fl["s"][len(pre):]):
                fl["s"] = pre + qt
    if MUTE and (dname in DFIELDS or dname == "BRKPrompt"):
        for fl in fields:
            if fl.get("t") == "B" and re.match(r"Has.*Audio", fl.get("n", "")):
                fl["v"] = "false"
    return j


def cj_walk(o, fn):
    """Credits.jet: traduz so os 'title' (funcoes); nomes ficam"""
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "title" and need(v):
                o[k] = fn(v)
            else:
                cj_walk(v, fn)
    elif isinstance(o, list):
        for v in o:
            cj_walk(v, fn)
    return o


class Instalacao:
    def __init__(self, game):
        self.game = game
        self.bk = os.path.join(game, BACKUP_DIR_NAME)
        self.tr = Tabelas()
        self.ap = Apply(self.tr)
        self.added = set()
        self.nwrite = 0

    # origem: backup (se ja instalou) ou o proprio jogo
    def orig(self, rel):
        b = os.path.join(self.bk, rel)
        return b if os.path.isfile(b) else os.path.join(self.game, rel)

    def put(self, rel, data):
        dst = os.path.join(self.game, rel)
        bak = os.path.join(self.bk, rel)
        if os.path.isfile(dst):
            if not os.path.exists(bak):
                os.makedirs(os.path.dirname(bak), exist_ok=True)
                shutil.copy2(dst, bak)
        else:
            self.added.add(rel.replace("\\", "/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(data)
        self.nwrite += 1

    def ex(self, rel):
        return os.path.isfile(os.path.join(self.game, rel))

    def loc_files(self):
        return [f for f in ["Localization.json"] + [f"{G}{g}/Localization.json" for g in GAMES] if self.ex(f)]

    def cred_html(self):
        return [f"{G}{g}/Credits.html" for g in GAMES if self.ex(f"{G}{g}/Credits.html")]

    def cred_jet(self):
        return [f"{G}{g}/Credits.jet" for g in GAMES if self.ex(f"{G}{g}/Credits.jet")]

    def content_files(self):
        out = []
        for g in GAMES:
            d = os.path.join(self.game, G, g, "content")
            if not os.path.isdir(d):
                continue
            for fn in sorted(os.listdir(d)):
                p = os.path.join(d, fn)
                name = fn[:-4] if fn.endswith(".jet") else fn
                if name not in RULES:
                    continue
                s, fl = RULES[name]
                if os.path.isfile(p):
                    out.append((s, f"{G}{g}/content/{fn}", fl))
                else:
                    for it in sorted(os.listdir(p)):
                        if os.path.isfile(os.path.join(p, it, "data.jet")):
                            out.append((s, f"{G}{g}/content/{fn}/{it}/data.jet", None))
        return out

    def instalar(self):
        tr = self.tr
        for lf in self.loc_files():
            p = self.orig(lf)
            j = rd(p)
            for k, v in list(j["table"]["en"].items()):
                if k in KEEP:
                    continue
                if isinstance(v, list):
                    j["table"]["en"][k] = [tr.get(x) or x if isinstance(x, str) else x for x in v]
                elif isinstance(v, str) and tr.get(v):
                    j["table"]["en"][k] = tr.get(v)
            self.put(lf, dump_like(j, p))
        for cf in self.cred_html():
            p = self.orig(cf)
            r = raw(p)
            t = r.decode("utf-8-sig")
            t = CRED_HTML.sub(lambda m: m.group(1) + (tr.get(m.group(2)) or m.group(2)) + m.group(3), t)
            self.put(cf, (b"\xef\xbb\xbf" if r[:3] == b"\xef\xbb\xbf" else b"") + t.encode("utf-8"))
        for cf in self.cred_jet():
            p = self.orig(cf)
            self.put(cf, dump_like(cj_walk(rd(p), lambda x: tr.get(x) or x), p))
        ctx = {}
        for s in SETS:
            c = load_table(f"ctx_{s}.json")
            if c:          # traducao POR CONTEXTO: vale so nos arquivos desse conjunto
                ctx[s] = Apply(Tabelas(tr.d, c))
        for s, rel, fields in self.content_files():
            p = self.orig(rel)
            j = rd(p)
            ap = ctx.get(s, self.ap)
            ITEM[0] = None
            if fields is None:
                ITEM[0] = rel.split("/")[-2]
                j = datajet(j, ap, rel.split("/")[-3])
                ITEM[0] = None
            else:
                j = walk(j, fields, ap)
            self.put(rel, dump_like(j, p))

    def finalizar(self):
        os.makedirs(self.bk, exist_ok=True)
        ap = os.path.join(self.bk, ADDED)
        antigos = set()
        if os.path.isfile(ap):
            with open(ap, encoding="utf-8") as f:
                antigos = {l.strip() for l in f if l.strip()}
        with open(ap, "w", encoding="utf-8") as f:
            f.write("\n".join(sorted(antigos | self.added)) + "\n")
        with open(os.path.join(self.bk, MARKER), "w", encoding="utf-8") as f:
            f.write("Backup dos arquivos originais (ingles) feito pelo instalador PT-BR.\n"
                    "Para voltar ao ingles, rode o instalador e escolha 'Desinstalar'.\n")


def instalar(game):
    if not os.path.isdir(FILES_DIR) or not any(n.startswith("tr_") for n in os.listdir(FILES_DIR)):
        raise SystemExit("ERRO: pasta 'files' nao encontrada ao lado do instalador.")
    ins = Instalacao(game)
    ja = os.path.isfile(os.path.join(ins.bk, MARKER))
    ins.instalar()
    ins.finalizar()
    print(f"\nPronto! {ins.nwrite} arquivos gravados" + (" (reinstalacao)." if ja else f"; originais salvos em {BACKUP_DIR_NAME}\\."))
    print("Lembrete: os itens traduzidos ficam sem voz (a narracao original e em ingles).")


def desinstalar(game):
    bdir = os.path.join(game, BACKUP_DIR_NAME)
    if not os.path.isdir(bdir):
        raise SystemExit("Nao achei o backup (_backup_ptbr). A traducao nao parece instalada.\n"
                         "Se precisar, use 'Verificar integridade dos arquivos' na Steam.")
    restored = 0
    for dp, _, fns in os.walk(bdir):
        for fn in fns:
            src = os.path.join(dp, fn)
            rel = os.path.relpath(src, bdir)
            if rel in (MARKER, ADDED):
                continue
            dst = os.path.join(game, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            restored += 1
    removed = 0
    ap = os.path.join(bdir, ADDED)
    if os.path.isfile(ap):
        with open(ap, encoding="utf-8") as f:
            for rel in (l.strip() for l in f):
                if rel and os.path.isfile(os.path.join(game, rel)):
                    os.remove(os.path.join(game, rel))
                    removed += 1
    shutil.rmtree(bdir)
    print(f"\nPronto! {restored} arquivos originais restaurados ({removed} arquivos novos removidos). O jogo voltou ao ingles.")


# ---------------------------------------------------------------- interface
def ask_path():
    while True:
        p = input("Cole o caminho da pasta 'The Jackbox Party Pack 4' (ou Enter para sair): ").strip().strip('"')
        if not p:
            raise SystemExit(0)
        if is_game_dir(p):
            return p
        print("Essa pasta nao parece ser a do Party Pack 4. Tente de novo.")


def main():
    ap = argparse.ArgumentParser(description="Traducao PT-BR do The Jackbox Party Pack 4")
    ap.add_argument("--pasta", help="pasta do jogo (se nao informar, procura na Steam)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--instalar", action="store_true")
    g.add_argument("--desinstalar", action="store_true")
    g.add_argument("--reinstalar", action="store_true", help="restaura os originais e instala de novo")
    a = ap.parse_args()
    interactive = not (a.instalar or a.desinstalar or a.reinstalar)

    print("=" * 60)
    print(" The Jackbox Party Pack 4 - Traducao PT-BR")
    print("=" * 60)

    if a.pasta:
        game = a.pasta
        if not is_game_dir(game):
            raise SystemExit(f"ERRO: '{game}' nao parece ser a pasta do Party Pack 4.")
    else:
        game = find_in_steam(GAME_DIR_NAME, is_game_dir)
        if game:
            print(f"Jogo encontrado em:\n  {game}")
        elif interactive:
            print("Nao achei o jogo automaticamente.")
            game = ask_path()
        else:
            raise SystemExit("ERRO: jogo nao encontrado. Use --pasta \"caminho\".")

    if interactive:
        installed = os.path.isdir(os.path.join(game, BACKUP_DIR_NAME))
        print(f"\nStatus: traducao {'INSTALADA' if installed else 'nao instalada'}\n")
        print("  1) Instalar / atualizar traducao PT-BR")
        print("  2) Desinstalar (voltar ao ingles)")
        print("  3) Reinstalar (restaurar os originais e instalar de novo)")
        print("  0) Sair")
        op = input("\nEscolha: ").strip()
        if op == "1":
            a.instalar = True
        elif op == "2":
            a.desinstalar = True
        elif op == "3":
            a.reinstalar = True
        else:
            return

    try:
        if a.instalar:
            instalar(game)
        elif a.desinstalar:
            desinstalar(game)
        else:
            if os.path.isdir(os.path.join(game, BACKUP_DIR_NAME)):
                desinstalar(game)
            instalar(game)
    except PermissionError as e:
        raise SystemExit(f"\nERRO de permissao: {e}\n"
                         "Feche o jogo e tente executar o instalador como administrador.")


if __name__ == "__main__":
    try:
        main()
    finally:
        if len(sys.argv) == 1:
            try:
                input("\nAperte Enter para fechar...")
            except EOFError:
                pass
