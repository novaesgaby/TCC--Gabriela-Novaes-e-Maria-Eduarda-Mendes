"""
Bloco 5: Calcula o EEV e os indicadores VSS e VEIP

1- Resolve o modelo determinístico com o arquivo EV e lê as decisões de 1º estágio (z, y_polo e y_ogr).
2- Fixa essas decisões no modelo estocástico e o resolve de novo. O lucro esperado obtido é o EEV.
3- Calcula os indicadores: VSS = RP − EEV e VEIP = WS − RP.
"""
"""
Calcula RP, EEV, WS, VSS e VEIP para as 20 instâncias do modelo PBIO.

PRÉ-REQUISITOS (arquivos na mesma pasta, gerados pelos seus códigos anteriores):
  - pbio_estocastico_v7.mod
  - pbio_deterministico_v7.mod
  - instancia_v7_{i}.dat          (i = 1..20)
  - det_ev_{i}.dat                (média ponderada de D, v_cost e gama)
  - det_ws_{i}_s1.dat / _s2.dat / _s3.dat

O QUE ESTE SCRIPT FAZ (e era o que faltava no código antigo):
  1) O modelo determinístico do EV passa a ESCREVER a solução de 1º estágio
     (z, y_polo, y_ogr) em arquivos texto via printf (antes ninguém escrevia isso,
     por isso o "param z_det" nunca era encontrado).
  2) Cria o modelo do EEV = modelo estocástico + restrições que FIXAM z, y_polo, y_ogr
     nos valores do EV (o arquivo pbio_eev_template.mod nunca existia).
  3) Resolve tudo e calcula:  VSS = RP - EEV   e   VEIP = WS - RP.

USO:
  python calcula_vss_veip.py              # todas as 20 instâncias
  python calcula_vss_veip.py 1            # só a instância 1
  python calcula_vss_veip.py 1 5 7        # instâncias 1, 5 e 7
"""
import re
import sys
import subprocess
import pandas as pd

PROBS = (0.2, 0.5, 0.3)
MOD_EST = "pbio_estocastico_v7.mod"
MOD_DET = "pbio_deterministico_v7.mod"
MOD_EEV = "pbio_eev_v7.mod"                    # gerado aqui (estocástico + fixações)


# ----------------------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------------------
def resolver_glpsol(mod_file, dat_file, out_file):
    """Roda o GLPK e devolve o valor objetivo. Levanta erro se não for ótimo."""
    r = subprocess.run(
        ["glpsol", "--mipgap", "0.0", "-m", mod_file, "-d", dat_file, "-o", out_file],
        capture_output=True, text=True,
    )
    try:
        with open(out_file, "r", encoding="utf-8") as f:
            texto = f.read()
    except FileNotFoundError:
        raise RuntimeError(f"GLPK falhou em {dat_file}:\n{r.stdout[-1500:]}\n{r.stderr[-500:]}")

    status = re.search(r"Status:\s+(.+)", texto)
    status = status.group(1).strip() if status else "?"
    if "OPTIMAL" not in status:
        raise RuntimeError(f"{mod_file} + {dat_file}: status = {status}\n{r.stdout[-1500:]}")

    m = re.search(r"Objective:\s+\S+\s*=\s*([-+0-9.eE]+)", texto)
    if not m:
        raise ValueError(f"Objetivo não encontrado em {out_file}")
    return float(m.group(1))


def criar_modelos():
    """Cria os modelos auxiliares a partir dos .mod oficiais já existentes."""
    # Estocástico com 1º estágio fixado (EEV)
    with open(MOD_EST, "r", encoding="utf-8") as f:
        est = f.read()
    eev = est + """

# ----- FIXAÇÃO DO 1º ESTÁGIO (solução do problema do valor esperado) -----
param z_fix{P, M, T};
param ypolo_fix{P, T};
param yogr_fix{R, T};

s.t. Fix_z{p in P, m in M, t in T}:    z[p,m,t]    = z_fix[p,m,t];
s.t. Fix_ypolo{p in P, t in T}:        y_polo[p,t] = ypolo_fix[p,t];
s.t. Fix_yogr{r in R, t in T}:         y_ogr[r,t]  = yogr_fix[r,t];
"""
    with open(MOD_EEV, "w", encoding="utf-8") as f:
        f.write(eev)


def ler_primeiro_estagio(out_file):
    """Lê z[p,m,t], y_polo[p,t] e y_ogr[r,t] do relatório de solução do GLPK (-o).
    Nomes longos ficam numa linha e os valores na linha seguinte; tratamos os dois casos.
    Retorna listas de tuplas em formato string, prontas para o .dat."""
    with open(out_file, "r", encoding="utf-8") as f:
        linhas = f.read().splitlines()

    def primeiro_numero(tokens):
        for tk in tokens:
            try:
                return float(tk)
            except ValueError:
                continue
        return None

    z, yp, yo = [], [], []
    k = 0
    while k < len(linhas):
        m = re.match(r"^\s*\d+\s+(\S+)\s*(.*)$", linhas[k])
        if m:
            nome = m.group(1).replace("'", "")
            if nome.startswith(("z[", "y_polo[", "y_ogr[")):
                resto = m.group(2).split()
                val = primeiro_numero(resto)
                if val is None and k + 1 < len(linhas):   # valores na linha seguinte
                    val = primeiro_numero(linhas[k + 1].split())
                    k += 1
                idx = nome[nome.index("[") + 1:-1].split(",")
                if nome.startswith("z["):
                    z.append((idx[0], idx[1], idx[2], f"{val:.12g}"))
                elif nome.startswith("y_polo["):
                    yp.append((idx[0], idx[1], str(int(round(val)))))
                else:
                    yo.append((idx[0], idx[1], str(int(round(val)))))
        k += 1
    return z, yp, yo


# ----------------------------------------------------------------------------------
# Blocos de cálculo
# ----------------------------------------------------------------------------------
def calcular_rp(i):
    return resolver_glpsol(MOD_EST, f"instancia_v7_{i}.dat", f"out_rp_{i}.txt")


def calcular_eev(i):
    """EV -> solução de 1º estágio -> fixa no estocástico -> EEV."""
    # 1. resolve o determinístico com a média (EV) e lê z, y_polo, y_ogr do arquivo -o
    resolver_glpsol(MOD_DET, f"det_ev_{i}.dat", f"out_ev_{i}.txt")

    z, yp, yo = ler_primeiro_estagio(f"out_ev_{i}.txt")
    if not z or not yp or not yo:
        raise RuntimeError(f"Instância {i}: não consegui ler z/y_polo/y_ogr de out_ev_{i}.txt")

    # 2. monta o .dat do EEV = dados estocásticos + valores fixos
    with open(f"instancia_v7_{i}.dat", "r", encoding="utf-8") as f:
        base = re.sub(r"\bend\s*;", "", f.read()).rstrip()

    bloco = "\n\nparam z_fix :=\n"
    bloco += "\n".join(f"    {p} {m} {t} {v}" for p, m, t, v in z) + ";\n"
    bloco += "\nparam ypolo_fix :=\n"
    bloco += "\n".join(f"    {p} {t} {v}" for p, t, v in yp) + ";\n"
    bloco += "\nparam yogr_fix :=\n"
    bloco += "\n".join(f"    {r} {t} {v}" for r, t, v in yo) + ";\n\nend;\n"

    dat_eev = f"dat_eev_{i}.dat"
    with open(dat_eev, "w", encoding="utf-8") as f:
        f.write(base + bloco)

    # 3. resolve
    return resolver_glpsol(MOD_EEV, dat_eev, f"out_eev_{i}.txt")


def calcular_ws(i):
    ws = []
    for s in (1, 2, 3):
        ws.append(resolver_glpsol(MOD_DET, f"det_ws_{i}_s{s}.dat", f"out_ws_{i}_s{s}.txt"))
    return sum(p * v for p, v in zip(PROBS, ws))


# ----------------------------------------------------------------------------------
# Principal
# ----------------------------------------------------------------------------------
def main(instancias):
    criar_modelos()
    resultados = []
    print(f"{'Inst':<4} | {'Porte':<7} | {'RP (R$)':>18} | {'EEV (R$)':>18} | "
          f"{'WS (R$)':>18} | {'VSS (R$)':>14} | {'VEIP (R$)':>14}")
    print("-" * 112)

    for i in instancias:
        porte = "Pequeno" if i <= 6 else ("Médio" if i <= 14 else "Grande")
        try:
            rp = calcular_rp(i)
            eev = calcular_eev(i)
            ws = calcular_ws(i)
        except Exception as e:
            print(f"{i:<4} | {porte:<7} | ERRO: {e}")
            continue

        vss = rp - eev
        veip = ws - rp
        resultados.append({
            "Instancia": i, "Porte": porte,
            "RP": round(rp, 2), "EEV": round(eev, 2), "WS": round(ws, 2),
            "VSS": round(vss, 2), "VSS_%": round(vss / eev * 100, 4) if eev else 0.0,
            "VEIP": round(veip, 2), "VEIP_%": round(veip / rp * 100, 4) if rp else 0.0,
        })
        print(f"{i:<4} | {porte:<7} | {rp:>18,.2f} | {eev:>18,.2f} | {ws:>18,.2f} | "
              f"{vss:>14,.2f} | {veip:>14,.2f}")

        # alertas de coerência teórica: EEV <= RP <= WS (problema de maximização)
        if eev > rp + 1e-3 or rp > ws + 1e-3:
            print(f"     ⚠ Instância {i}: ordem EEV <= RP <= WS violada — confira os dados.")

    df = pd.DataFrame(resultados)
    df.to_csv("tabela_resultados_finais_20_instancias.csv", sep=";", decimal=",", index=False)
    print("\nTabela salva em tabela_resultados_finais_20_instancias.csv")


if __name__ == "__main__":
    # ignora flags do Jupyter/Colab (ex.: -f kernel.json)
    args = [int(a) for a in sys.argv[1:] if a.isdigit()]
    main(args if args else range(1, 21))
