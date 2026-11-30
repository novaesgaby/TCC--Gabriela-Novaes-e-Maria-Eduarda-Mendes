"""
Bloco 4: Calcula o WS (Wait-and-See)
------------------------------------
Resolve o modelo determinístico para cada um dos três arquivos de cenário de cada instância e pondera os lucros ótimos pelas probabilidades: 
WS = 0,2·WS_S1 + 0,5·WS_S2 + 0,3·WS_S3. Aqui cada cenário é resolvido com informação perfeita, ou seja, as decisões de 1º estágio podem ser diferentes em cada um.
"""
import re
import subprocess

# 1. Recria o arquivo do modelo determinístico com o nome correto pbio_deterministico_v7.mod
codigo_mod_deterministico_v7 = """
set T := 1..24;
set P;
set R;
set M;

param alfa{M};
param beta_trans := 0.02;
param beta_arm   := 0.01;
param beta_proc  := 0.015;

param gama{P, M, T};
param D{T};
param v_cost{T};

param AZ{P, T};
param Z_barra{P, M, T};
param TF{T};
param Capacidade_Usina;
param OfertaOGR{R, T};
param CompraMax{T};

param Cap_Descarga{T};
param Cap_Armazenagem{T};
param Cap_Frota_Caminhoes{T};
param Cap_Carregamento{T};

param Custo_Fixo_Polo{P};
param Custo_Fixo_OGR{R};

param preco_biodiesel;
param preco_farelo{M};
param rend_farelo{M};
param preco_glicerina;
param rend_glicerina;
param preco_carbono;

param PC{P, M};
param GTC{P};
param CC;
param C_OGR{R};
param Custo_Estoque_Semente{M};
param penalidade_deficit default preco_biodiesel * 1.2;

var z{P, M, T} >= 0;
var y_polo{P, T} binary;
var y_ogr{R, T} binary;

var gx{P, M, T} >= 0;
var ogr_x{R, T} >= 0;
var w{M, T} >= 0;
var v{T} >= 0;
var estoque_semente{M, T} >= 0;
var deficit{T} >= 0;
var sub_ogr{t in T} >= 0;

maximize Lucro_Total:
    - sum{p in P, t in T} (Custo_Fixo_Polo[p] * y_polo[p,t])
    - sum{r in R, t in T} (Custo_Fixo_OGR[r] * y_ogr[r,t])
    - sum{p in P, m in M, t in T} (PC[p,m] * z[p,m,t])
    + sum{t in T} (
        preco_biodiesel * (sum{m in M} (alfa[m] * (1 - beta_proc) * w[m,t]) + sum{r in R} ogr_x[r,t] + v[t])
        + sum{m in M} (preco_farelo[m] * rend_farelo[m] * w[m,t])
        + preco_glicerina * rend_glicerina * (sum{m in M} (alfa[m] * (1 - beta_proc) * w[m,t]) + sum{r in R} ogr_x[r,t])
        + preco_carbono * (sum{m in M} (alfa[m] * (1 - beta_proc) * w[m,t]) + sum{r in R} ogr_x[r,t])
    )
    - sum{t in T} (
        sum{p in P, m in M} (GTC[p] * gx[p,m,t])
        + sum{m in M} (CC * w[m,t])
        + sum{r in R} (C_OGR[r] * ogr_x[r,t])
        + v_cost[t] * v[t]
        + v_cost[t] * sub_ogr[t]
        + sum{m in M} (Custo_Estoque_Semente[m] * estoque_semente[m,t])
        + penalidade_deficit * deficit[t]
    );

s.t. Limite_Area_Disponivel{p in P, m in M, t in T}:
    z[p,m,t] <= Z_barra[p,m,t] * y_polo[p,t];

s.t. Cumprimento_Selo_Social{t in T}:
    sum{p in P, m in M} (z[p,m,t] / AZ[p,t]) >= TF[t];

s.t. Atendimento_Demanda{t in T}:
    sum{m in M} (alfa[m] * (1 - beta_proc) * w[m,t]) + sum{r in R} ogr_x[r,t] + v[t] + deficit[t] >= D[t];

s.t. Balanco_Massa_Agricola{p in P, m in M, t in T}:
    gx[p,m,t] <= (1 - beta_trans) * gama[p,m,t] * z[p,m,t];

s.t. Balanco_Estoque_Inicial{m in M}:
    estoque_semente[m, 1] = sum{p in P} gx[p, m, 1] * (1 - beta_arm) - w[m, 1];

s.t. Balanco_Estoque_Subsequente{m in M, t in T: t > 1}:
    estoque_semente[m, t] = estoque_semente[m, t-1] + sum{p in P} gx[p, m, t] * (1 - beta_arm) - w[m, t];

s.t. Capacidade_Industrial{t in T}:
    sum{m in M} w[m,t] <= Capacidade_Usina;

s.t. Percentual_Minimo_OGR{t in T}:
    sum{r in R} ogr_x[r,t] + sub_ogr[t] >= 0.14 * D[t];

s.t. Disponibilidade_Max_OGR{r in R, t in T}:
    ogr_x[r,t] <= OfertaOGR[r,t] * y_ogr[r,t];

s.t. Teto_Compra_Externa{t in T}:
    v[t] <= CompraMax[t];

s.t. Limite_Descarga_Usina{t in T}:
    sum{p in P, m in M} gx[p,m,t] <= Cap_Descarga[t];

s.t. Limite_Armazenagem_Silos{t in T}:
    sum{m in M} estoque_semente[m,t] <= Cap_Armazenagem[t];

s.t. Limite_Frota_Caminhoes{t in T}:
    sum{p in P, m in M} gx[p,m,t] <= Cap_Frota_Caminhoes[t];

s.t. Limite_Carregamento_Expedicao{t in T}:
    (sum{m in M} (alfa[m] * (1 - beta_proc) * w[m,t]) + sum{r in R} ogr_x[r,t] + v[t]) <= Cap_Carregamento[t];
"""

with open("pbio_deterministico_v7.mod", "w", encoding="utf-8") as f:
    f.write(codigo_mod_deterministico_v7)

probs = (0.2, 0.5, 0.3)

def gerar_dats_deterministicos(i):
    with open(f"instancia_v7_{i}.dat", "r", encoding="utf-8") as f:
        texto = f.read()

    d_matches = re.findall(r'\[(\d+),\s*\*\]\s*:=\s*S1\s+([\d.]+)\s+S2\s+([\d.]+)\s+S3\s+([\d.]+)', texto)
    D_dict = {int(t): (float(s1), float(s2), float(s3)) for t, s1, s2, s3 in d_matches[:24]}
    v_dict = {int(t): (float(s1), float(s2), float(s3)) for t, s1, s2, s3 in d_matches[24:48]}

    gama_matches = re.findall(r'\[([\w_]+),\s*([\w_]+),\s*(\d+),\s*\*\]\s*:=\s*S1\s+([\d.]+)\s+S2\s+([\d.]+)\s+S3\s+([\d.]+)', texto)
    gama_dict = {(p, m, int(t)): (float(s1), float(s2), float(s3)) for p, m, t, s1, s2, s3 in gama_matches}

    texto_base = re.sub(r'set\s+S\s*:=.*?;', '', texto, flags=re.DOTALL)
    texto_base = re.sub(r'param\s+pi\s*:=.*?;', '', texto_base, flags=re.DOTALL)
    texto_base = re.sub(r'\bend\s*;', '', texto_base).strip()

    def substituir_bloco(txt, nome_param, novo_conteudo):
        padrao = r'param\s+' + nome_param + r'\s*:=.*?;'
        if not re.search(padrao, txt, flags=re.DOTALL):
            return txt + "\n\n" + novo_conteudo
        return re.sub(padrao, novo_conteudo, txt, flags=re.DOTALL)

    def salvar(nome_arq, D_vals, v_vals, gama_vals):
        txt = texto_base
        bloco_d = "param D :=\n    " + " ".join([f"{t} {D_vals[t]}" for t in range(1, 25)]) + ";"
        bloco_v = "param v_cost := " + " ".join([f"{t} {v_vals[t]}" for t in range(1, 25)]) + ";"
        linhas_g = [f"    [{p}, {m}, {t}] {gama_vals[(p, m, t)]}" for (p, m, t) in gama_vals.keys()]
        bloco_g = "param gama :=\n" + "\n".join(linhas_g) + ";"

        txt = substituir_bloco(txt, "D", bloco_d)
        txt = substituir_bloco(txt, "v_cost", bloco_v)
        txt = substituir_bloco(txt, "gama", bloco_g)

        with open(nome_arq, "w", encoding="utf-8") as out:
            out.write(txt + "\n\nend;\n")

    D_ev = {t: round(sum(probs[k] * D_dict[t][k] for k in range(3)), 4) for t in range(1, 25)}
    v_ev = {t: round(sum(probs[k] * v_dict[t][k] for k in range(3)), 4) for t in range(1, 25)}
    gama_ev = {key: round(sum(probs[k] * vals[k] for k in range(3)), 4) for key, vals in gama_dict.items()}
    salvar(f"det_ev_{i}.dat", D_ev, v_ev, gama_ev)

    for idx_s in range(3):
        D_s = {t: D_dict[t][idx_s] for t in range(1, 25)}
        v_s = {t: v_dict[t][idx_s] for t in range(1, 25)}
        gama_s = {key: vals[idx_s] for key, vals in gama_dict.items()}
        salvar(f"det_ws_{i}_s{idx_s+1}.dat", D_s, v_s, gama_s)

# Recria os arquivos .dat limpos para as 20 instâncias
for i in range(1, 21):
    gerar_dats_deterministicos(i)

print("Arquivos .dat determinísticos recriados com sucesso com todas as estruturas preservadas!\n")

def resolver_glpsol(mod_file, dat_file, out_file):
    subprocess.run(
        ["glpsol", "--mipgap", "0.0", "-m", mod_file, "-d", dat_file, "-o", out_file],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    with open(out_file, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("Objective:") or "Objective:" in line:
                partes = line.split()
                for p_val in partes:
                    try:
                        val_f = float(p_val.replace(',', ''))
                        if val_f > 1000:
                            return val_f
                    except ValueError:
                        continue
    raise ValueError(f"Objetivo não encontrado em {out_file}")

ws_dict = {}
print(f"{'Inst':<4} | {'Porte':<7} | {'WS Ponderado (R$)':>20}")
print("-" * 40)

for i in range(1, 21):
    porte = "Pequeno" if i <= 6 else ("Médio" if i <= 14 else "Grande")

    ws_s1 = resolver_glpsol("pbio_deterministico_v7.mod", f"det_ws_{i}_s1.dat", f"out_ws_{i}_s1.txt")
    ws_s2 = resolver_glpsol("pbio_deterministico_v7.mod", f"det_ws_{i}_s2.dat", f"out_ws_{i}_s2.txt")
    ws_s3 = resolver_glpsol("pbio_deterministico_v7.mod", f"det_ws_{i}_s3.dat", f"out_ws_{i}_s3.txt")

    ws_val = probs[0] * ws_s1 + probs[1] * ws_s2 + probs[2] * ws_s3
    ws_dict[i] = ws_val

    print(f"{i:<4} | {porte:<7} | {ws_val:>20,.2f}")

print("\nCálculo do WS concluído sem erros para todas as instâncias!")
