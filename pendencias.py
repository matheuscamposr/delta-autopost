"""Decide se há algo para postar agora.

Usa só a biblioteca padrão: roda no começo de cada execução, antes de instalar qualquer
dependência, para que as execuções "sem nada a fazer" terminem em segundos.

O robô acorda várias vezes por dia (ver .github/workflows/postar.yml). Em cada vez:
  - post do dia: pendente a partir de HORA_DIARIO, se ainda não houve post do dia hoje;
  - extras de programados.json: pendentes quando o horário chegou (até LIMITE_ATRASO depois).
"""
from __future__ import annotations

import json
import os
from datetime import datetime, time, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).parent
BRT = timezone(timedelta(hours=-3))  # Brasília (sem horário de verão)
HORA_DIARIO = time(11, 30)
LIMITE_ATRASO = timedelta(hours=6)   # extra atrasado mais que isso é descartado


def agora() -> datetime:
    """Hora atual em Brasília. Para testes: AGORA="AAAA-MM-DD HH:MM" ou HOJE="AAAA-MM-DD"."""
    if os.environ.get("AGORA"):
        return datetime.fromisoformat(os.environ["AGORA"]).replace(tzinfo=BRT)
    if os.environ.get("HOJE"):
        return datetime.fromisoformat(os.environ["HOJE"] + " 12:00").replace(tzinfo=BRT)
    return datetime.now(BRT)


def _ler(nome: str, padrao):
    p = BASE / nome
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else padrao


def carregar_programados() -> list[dict]:
    return _ler("programados.json", [])


def diario_pendente(estado: dict, ag: datetime) -> bool:
    if ag.time() < HORA_DIARIO:
        return False
    hoje = ag.date().isoformat()
    return not any(h.get("data") == hoje and not h.get("extra") for h in estado.get("historico", []))


def extras_pendentes(estado: dict, programados: list[dict], ag: datetime) -> list[dict]:
    feitos = set(estado.get("extras_feitos", []))
    pend = []
    for p in programados:
        quando = datetime.fromisoformat(p["quando"]).replace(tzinfo=BRT)
        if p["id"] not in feitos and quando <= ag <= quando + LIMITE_ATRASO:
            pend.append(p)
    return sorted(pend, key=lambda p: p["quando"])


def main() -> int:
    ag = agora()
    estado = _ler("estado.json", {})
    teste = bool(os.environ.get("HOJE"))
    diario = diario_pendente(estado, ag)
    extras = extras_pendentes(estado, carregar_programados(), ag)
    tem = teste or diario or bool(extras)
    print(f"{ag:%d/%m/%Y %H:%M} (Brasília) | post do dia pendente: {'sim' if diario else 'não'} | "
          f"extras: {', '.join(p['id'] for p in extras) or 'nenhum'}" + (" | modo teste" if teste else ""))
    if not tem:
        print("Nada para postar agora.")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"tem={'1' if tem else '0'}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
