# detector.py
# Detector de Senhas Fracas — básico mas robusto
# Uso:
#   1) Interativo:    python detector.py
#   2) Em lote:       python detector.py caminho/para/senhas.txt   (uma senha por linha)

import sys
import re
import getpass
from typing import Dict, List

# Pequena lista embutida de senhas comuns (apenas exemplos; não exaustivo)
COMMON_PASSWORDS = {
    "123456", "12345678", "123456789", "111111", "123123", "qwerty",
    "abc123", "password", "senha", "admin", "iloveyou", "000000",
    "letmein", "dragon", "sunshine", "princess"
}

SEQUENCES = [
    "0123456789",
    "abcdefghijklmnopqrstuvwxyz",
    "qwertyuiop", "asdfghjkl", "zxcvbnm"
]

def has_upper(s: str) -> bool:
    return re.search(r"[A-Z]", s) is not None

def has_lower(s: str) -> bool:
    return re.search(r"[a-z]", s) is not None

def has_digit(s: str) -> bool:
    return re.search(r"[0-9]", s) is not None

def has_special(s: str) -> bool:
    # Qualquer coisa que não seja letra ou número
    return re.search(r"[^A-Za-z0-9]", s) is not None

def has_repeated_run(s: str, run_len: int = 3) -> bool:
    # Ex.: 'aaa', '111', '!!!!!'
    return re.search(r"(.)\1{" + str(run_len - 1) + r",}", s) is not None

def contains_sequence(s: str, min_len: int = 4) -> bool:
    s_low = s.lower()
    for seq in SEQUENCES:
        if any(seq[i:i+min_len] in s_low for i in range(len(seq) - min_len + 1)):
            return True
        rev = seq[::-1]
        if any(rev[i:i+min_len] in s_low for i in range(len(rev) - min_len + 1)):
            return True
    return False

def analyze_password(pw: str, min_len: int = 8) -> Dict:
    metrics = {
        "length": len(pw),
        "len_ok": len(pw) >= min_len,
        "upper": has_upper(pw),
        "lower": has_lower(pw),
        "digit": has_digit(pw),
        "special": has_special(pw),
        "repeated": has_repeated_run(pw, 3),
        "sequence": contains_sequence(pw, 4),
        "common": pw.lower() in COMMON_PASSWORDS
    }

    # Pontuação simples: 1 ponto por critério atendido
    points = 0
    for key in ["len_ok", "upper", "lower", "digit", "special"]:
        if metrics[key]:
            points += 1

    # Penalidades
    penalty = 0
    if metrics["common"]:
        penalty += 2
    if metrics["sequence"]:
        penalty += 1
    if metrics["repeated"]:
        penalty += 1

    adjusted = max(points - penalty, 0)

    if adjusted <= 2:
        label = "FRACA"
        emoji = "🚨"
    elif adjusted in (3, 4):
        label = "MÉDIA"
        emoji = "⚠️"
    else:
        label = "FORTE"
        emoji = "✅"

    metrics["points"] = points
    metrics["penalty"] = penalty
    metrics["adjusted"] = adjusted
    metrics["label"] = label
    metrics["emoji"] = emoji
    return metrics

def build_tips(pw: str, m: Dict, min_len: int = 8) -> List[str]:
    tips: List[str] = []
    if not m["len_ok"]:
        tips.append(f"Use pelo menos {min_len} caracteres.")
    if not m["upper"]:
        tips.append("Adicione letras MAIÚSCULAS.")
    if not m["lower"]:
        tips.append("Adicione letras minúsculas.")
    if not m["digit"]:
        tips.append("Adicione números.")
    if not m["special"]:
        tips.append("Adicione caracteres especiais (ex.: ! @ # $ % & * _ -).")
    if m["sequence"]:
        tips.append("Evite sequências óbvias como 1234, abcd, qwerty.")
    if m["repeated"]:
        tips.append("Evite repetições longas como 'aaa' ou '111'.")
    if m["common"]:
        tips.append("Não use senhas comuns/fáceis.")
    # Dica geral (boa prática)
    if m["label"] != "FORTE":
        tips.append("Uma boa abordagem é usar uma 'passphrase' com 3–4 palavras aleatórias e símbolos.")
    return tips

def print_result(pw: str, m: Dict, min_len: int = 8) -> None:
    tips = build_tips(pw, m, min_len)
    print(f"[{m['label']}] {m['emoji']}  {pw if len(pw) <= 30 else pw[:27] + '...'}")
    if tips:
        print("  Dicas:")
        for t in tips:
            print(f"   • {t}")

def interactive_mode(min_len: int = 8) -> None:
    print("*-*-*- Detector de Senhas Fracas -*-*-*")
    print(f"Critérios: mínimo {min_len} caracteres, mistura de maiúsculas, minúsculas, números e especiais.\n")
    try:
        pw = getpass.getpass("Digite uma senha para avaliar (entrada ocultada): ")
    except Exception:
        # Em alguns ambientes (ex.: terminais integrados) o getpass não oculta.
        pw = input("Digite uma senha para avaliar (AVISO: visível): ")
    m = analyze_password(pw, min_len=min_len)
    print()
    print_result(pw, m, min_len=min_len)

def batch_mode(path: str, min_len: int = 8) -> None:
    print(f"=== Avaliando senhas do arquivo: {path} ===")
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = [ln.strip() for ln in f.readlines()]
    except Exception as e:
        print(f"Erro ao ler arquivo: {e}")
        return
    for ln in lines:
        if not ln:
            continue
        m = analyze_password(ln, min_len=min_len)
        print_result(ln, m, min_len)
        print()

def main():
    # Uso simples: python detector.py           (modo interativo)
    #            : python detector.py senhas.txt (uma senha por linha)
    if len(sys.argv) > 1:
        batch_mode(sys.argv[1], min_len=8)
    else:
        interactive_mode(min_len=8)

if __name__ == "__main__":
    main()
