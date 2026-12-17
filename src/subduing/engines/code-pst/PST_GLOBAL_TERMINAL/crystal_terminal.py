#!/usr/bin/env python3
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from typing import Callable, Dict, List

FIVE_BLOCKS = ("EXPERIMENT", "OBSERVE", "INTERPRET", "VERIFY", "RESULT")

# Codes ANSI 24-bit (truecolor) fidèles aux teintes demandées :
# - chaînes entre "" : vert
# - crochets [] : jaune
# - parenthèses () : rouge
# - deux-points : : orange
# - 5 blocs : bleu
# - && : mauve
# - < : or
# - > : diamant (cyan cristallin)
# - == : rose fuchsia
# - = : beige
# - => : bleu de nuit
# - <= : rouge sombre
# - commentaires : gris clair
ANSI_PALETTE: Dict[str, str] = {
    "reset": "\033[0m",
    "crystal_header": "\033[38;2;180;235;255m\033[1m",
    "crystal_border": "\033[38;2;125;185;225m",
    "bg_pro_banner": "\033[48;2;15;23;42m",
    "green_string": "\033[38;2;34;197;94m",
    "yellow_bracket": "\033[38;2;250;204;21m",
    "red_paren": "\033[38;2;239;68;68m",
    "orange_colon": "\033[38;2;249;115;22m",
    "blue_block": "\033[38;2;59;130;246m\033[1m",
    "mauve_and": "\033[38;2;168;85;247m\033[1m",
    "gold_lt": "\033[38;2;234;179;8m",
    "diamond_gt": "\033[38;2;56;189;248m",
    "fuchsia_eq": "\033[38;2;232;121;249m",
    "beige_assign": "\033[38;2;222;184;135m",
    "night_blue_arrow": "\033[38;2;29;78;216m\033[1m",
    "dark_red_le": "\033[38;2;153;27;27m\033[1m",
    "light_gray_comment": "\033[38;2;203;213;225m",
    "btn_run": "\033[38;2;16;185;129m\033[1m",
    "btn_clear": "\033[38;2;245;158;11m\033[1m",
    "btn_restart": "\033[38;2;96;165;250m\033[1m",
}

TOKEN_PATTERN = re.compile(
    r'(?P<comment>(?://|#).*$)'
    r'|(?P<string>"(?:\\.|[^"\\])*")'
    r'|(?P<block>\b(?:EXPERIMENT|OBSERVE|INTERPRET|VERIFY|RESULT)\b)'
    r'|(?P<fat_arrow>=>)'
    r'|(?P<le><=)'
    r'|(?P<eq>==)'
    r'|(?P<and>&&)'
    r'|(?P<lt><)'
    r'|(?P<gt>>)'
    r'|(?P<assign>=)'
    r'|(?P<bracket>[\[\]])'
    r'|(?P<paren>[()])'
    r'|(?P<colon>:)',
    re.MULTILINE,
)

TOKEN_COLOR_MAP: Dict[str, str] = {
    "comment": ANSI_PALETTE["light_gray_comment"],
    "string": ANSI_PALETTE["green_string"],
    "block": ANSI_PALETTE["blue_block"],
    "fat_arrow": ANSI_PALETTE["night_blue_arrow"],
    "le": ANSI_PALETTE["dark_red_le"],
    "eq": ANSI_PALETTE["fuchsia_eq"],
    "and": ANSI_PALETTE["mauve_and"],
    "lt": ANSI_PALETTE["gold_lt"],
    "gt": ANSI_PALETTE["diamond_gt"],
    "assign": ANSI_PALETTE["beige_assign"],
    "bracket": ANSI_PALETTE["yellow_bracket"],
    "paren": ANSI_PALETTE["red_paren"],
    "colon": ANSI_PALETTE["orange_colon"],
}


def highlight_crystal_line(line: str) -> str:
    """Colorie une ligne PST / X selon les règles crystal."""
    parts: List[str] = []
    last_idx = 0
    for match in TOKEN_PATTERN.finditer(line):
        start, end = match.span()
        if start > last_idx:
            parts.append(line[last_idx:start])
        kind = match.lastgroup
        color = TOKEN_COLOR_MAP.get(kind or "", "")
        reset = ANSI_PALETTE["reset"] if color else ""
        parts.append(f"{color}{match.group(0)}{reset}")
        last_idx = end
    if last_idx < len(line):
        parts.append(line[last_idx:])
    return "".join(parts)


def highlight_crystal_source(source: str) -> str:
    """Colorie un bloc multi-lignes PST / X."""
    return "\n".join(highlight_crystal_line(ln) for ln in source.splitlines())


@dataclass
class CrystalTerminalController:
    """Terminal style crystal avec positions dédiées pour Exécuter, Nettoyer et Redémarrer."""

    background_profile: str = "image_professionnelle_crystal"
    session_id: int = 1
    output_buffer: List[str] = field(default_factory=list)
    runner: Callable[[str], str] | None = None

    def control_bar_positions(self) -> Dict[str, str]:
        return {
            "gauche_executer": "[ ▶ EXÉCUTER ]",
            "centre_nettoyer": "[ ✦ NETTOYER ]",
            "droite_redemarrer": "[ ↻ REDÉMARRER ]",
        }

    def render_toolbar(self) -> str:
        pos = self.control_bar_positions()
        b_border = ANSI_PALETTE["crystal_border"]
        b_head = ANSI_PALETTE["crystal_header"]
        rst = ANSI_PALETTE["reset"]
        return (
            f"{b_border}╔══════════════════════════════════════════════════════════════════════╗{rst}\n"
            f"{b_border}║ {b_head}PST / X CRYSTAL TERMINAL · FOND: {self.background_profile} · S#{self.session_id}{b_border} ║{rst}\n"
            f"{b_border}║ {ANSI_PALETTE['btn_run']}{pos['gauche_executer']}{rst}"
            f"        {ANSI_PALETTE['btn_clear']}{pos['centre_nettoyer']}{rst}"
            f"        {ANSI_PALETTE['btn_restart']}{pos['droite_redemarrer']}{rst} {b_border}║{rst}\n"
            f"{b_border}╚══════════════════════════════════════════════════════════════════════╝{rst}"
        )

    def execute(self, code: str) -> str:
        highlighted = highlight_crystal_source(code)
        if self.runner is not None:
            result = self.runner(code)
        else:
            proc = subprocess.run(
                ["pst-x", "--all-demos"],
                capture_output=True,
                text=True,
                check=False,
            )
            result = (proc.stdout or proc.stderr or "").strip()
        entry = f"{highlighted}\n{ANSI_PALETTE['crystal_border']}── SORTIE ──{ANSI_PALETTE['reset']}\n{result}"
        self.output_buffer.append(entry)
        return entry

    def clear(self) -> str:
        self.output_buffer.clear()
        return "\033[2J\033[H" + self.render_toolbar()

    def restart(self) -> str:
        self.output_buffer.clear()
        self.session_id += 1
        return self.render_toolbar() + "\n" + highlight_crystal_line("# Session crystal redémarrée")


if __name__ == "__main__":
    sample = (
        "# Commentaire en gris clair au démarrage\n"
        'EXPERIMENT: items = ["alpha", "beta"] && x <= 10 => y == 20\n'
        "OBSERVE: (a < b) && (c > d)\n"
        "RESULT: ok"
    )
    term = CrystalTerminalController(runner=lambda _c: "OK · Exécution crystal validée")
    print(term.render_toolbar())
    print(term.execute(sample))
    print(term.restart())
