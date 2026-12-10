from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List

from PST_CORE.AVANCE.pst_core_avance import PSTCoreAvance


@dataclass
class PSTSyntaxNode:
    kind: str
    name: str
    children: List["PSTSyntaxNode"]
    raw: str


class PSTNestedSyntaxError(ValueError):
    """Erreur levée lorsqu'une syntaxe n'est pas conforme aux règles PST."""


ALLOWED_CONSTRUCTS = {
    "PST_BLOCK",
    "PST_EXPR",
    "PST_CALL",
    "PST_IF",
    "PST_FOR",
    "PST_WHILE",
    "PST_RETURN",
    "PST_PIPE",
}


class PSTNestedSyntaxEngine:
    """Parseur, évaluateur et compilateur C11 de syntaxes imbriquées strictement PST."""

    TOKEN_RE = re.compile(
        r"\b(PST_BLOCK|PST_EXPR|PST_CALL|PST_IF|PST_FOR|PST_WHILE|PST_RETURN|PST_PIPE)\b\s*\{"
    )

    def validate_and_parse(self, source: str) -> PSTSyntaxNode:
        cleaned = source.strip()
        if not cleaned:
            raise PSTNestedSyntaxError("Syntaxe PST vide.")

        foreign_patterns = [
            r"^\s*(def|class|import|from)\s+",
            r"^\s*(function|const|let|var)\s+",
            r"#include\s*<",
        ]
        for pat in foreign_patterns:
            if re.search(pat, cleaned, flags=re.MULTILINE):
                raise PSTNestedSyntaxError(
                    "Syntaxe externe détectée : seules les syntaxes imbriquées PST sont acceptées."
                )

        brace_depth = 0
        paren_depth = 0
        for ch in cleaned:
            if ch == "{":
                brace_depth += 1
            elif ch == "}":
                brace_depth -= 1
            elif ch == "(":
                paren_depth += 1
            elif ch == ")":
                paren_depth -= 1
            if brace_depth < 0 or paren_depth < 0:
                raise PSTNestedSyntaxError("Déséquilibre de délimiteurs dans la syntaxe PST.")

        if brace_depth != 0 or paren_depth != 0:
            raise PSTNestedSyntaxError("Délimiteurs non fermés dans la syntaxe PST.")

        root = PSTSyntaxNode(kind="ROOT", name="PST_PROGRAM", children=[], raw=cleaned)
        for match in self.TOKEN_RE.finditer(cleaned):
            construct = match.group(1)
            if construct not in ALLOWED_CONSTRUCTS:
                raise PSTNestedSyntaxError(f"Constructeur PST non autorisé : {construct}")
            start_idx = match.start()
            snippet = cleaned[start_idx : min(len(cleaned), start_idx + 120)]
            root.children.append(
                PSTSyntaxNode(kind="CONSTRUCT", name=construct, children=[], raw=snippet)
            )

        if not root.children:
            raise PSTNestedSyntaxError(
                "Aucun constructeur imbriqué PST reconnu (attendu: PST_BLOCK, PST_EXPR, PST_CALL, PST_IF, PST_FOR, PST_WHILE, PST_RETURN, PST_PIPE)."
            )

        return root

    def _eval_arithmetic(self, expr: str, ctx: Dict[str, Any]) -> Any:
        expr_str = expr.strip()
        for k, v in ctx.items():
            if isinstance(v, (int, float)):
                expr_str = re.sub(rf"\b{re.escape(k)}\b", str(v), expr_str)
        if re.fullmatch(r"[0-9+\-*/().\s]+", expr_str):
            return eval(expr_str, {"__builtins__": {}}, {})
        return None

    def evaluate_nested(self, source: str, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        ctx = dict(context or {})
        tree = self.validate_and_parse(source)
        constructs = [child.name for child in tree.children]
        nesting_level = source.count("{")

        expr_values: List[Any] = []
        for expr_match in re.finditer(r"PST_EXPR\(([^()]+)\)", source):
            val = self._eval_arithmetic(expr_match.group(1), ctx)
            if val is not None:
                expr_values.append(val)

        loop_runs: List[Dict[str, Any]] = []
        for for_match in re.finditer(
            r"PST_FOR\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s+in\s+range\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*\)\s*\{([^}]*)\}",
            source,
        ):
            var_name = for_match.group(1)
            start_i = int(for_match.group(2))
            end_i = int(for_match.group(3))
            body = for_match.group(4)
            inner_vals: List[Any] = []
            for i in range(start_i, end_i):
                local_ctx = {**ctx, var_name: i}
                for m in re.finditer(r"PST_EXPR\(([^()]+)\)", body):
                    v = self._eval_arithmetic(m.group(1), local_ctx)
                    if v is not None:
                        inner_vals.append(v)
            loop_runs.append({"kind": "PST_FOR", "var": var_name, "values": inner_vals})

        for while_match in re.finditer(
            r"PST_WHILE\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*<\s*(\d+)\s*\)\s*\{([^}]*)\}",
            source,
        ):
            var_name = while_match.group(1)
            limit_val = int(while_match.group(2))
            body = while_match.group(3)
            cur = int(ctx.get(var_name, 0))
            steps = 0
            while_vals: List[Any] = []
            while cur < limit_val and steps < 32:
                local_ctx = {**ctx, var_name: cur}
                for m in re.finditer(r"PST_EXPR\(([^()]+)\)", body):
                    v = self._eval_arithmetic(m.group(1), local_ctx)
                    if v is not None:
                        while_vals.append(v)
                cur += 1
                steps += 1
            loop_runs.append({"kind": "PST_WHILE", "var": var_name, "steps": steps, "values": while_vals})

        return {
            "valid_pst_syntax": True,
            "nesting_depth": nesting_level,
            "constructs": constructs,
            "evaluated_expressions": expr_values,
            "loop_runs": loop_runs,
            "context_keys": sorted(ctx.keys()),
        }

    def execute_c11_from_nested(
        self,
        source: str,
        context: Dict[str, Any] | None = None,
        core: PSTCoreAvance | None = None,
    ) -> Dict[str, Any]:
        """Valide la syntaxe imbriquée PST et exécute le résultat calculé via le compilateur C11."""
        result = self.evaluate_nested(source, context=context)
        total_acc = 0
        for val in result["evaluated_expressions"]:
            if isinstance(val, (int, float)):
                total_acc += int(val)
        for run in result["loop_runs"]:
            for v in run.get("values", []):
                if isinstance(v, (int, float)):
                    total_acc += int(v)

        compiler_core = core or PSTCoreAvance()
        c_line = f'    printf("PST_NESTED_C11=%d' + chr(92) + f'n", {total_acc});'
        c11_out = compiler_core.run_c11_step(c_line)
        return {
            "nested": result,
            "c11_total": total_acc,
            "c11": c11_out,
        }

    def format_pst_signature_view(self, execution_result: dict) -> dict:
        constructs = list((execution_result or {}).get("constructs", []))
        depth = int((execution_result or {}).get("nesting_depth", 0) or 0)
        values = list((execution_result or {}).get("evaluated_expressions", []))
        loops = list((execution_result or {}).get("loop_runs", []))
        return {
            "pst_view": "PST-X / SIGNATURE-2.0",
            "constructs_count": len(constructs),
            "constructs": constructs,
            "nesting_depth": depth,
            "evaluated_expressions": values,
            "loop_runs_count": len(loops),
        }
