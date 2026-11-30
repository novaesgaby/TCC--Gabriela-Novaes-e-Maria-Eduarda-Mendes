"""
Bloco 3: Gera os arquivos de entrada do EV e do WS
---------------------------------------------------
Lê cada instância estocástica (pbio7e1.dat ... pbio7e20.dat) e cria arquivos determinísticos:

- EV: 1 arquivo por instância (pbio7d1.dat ... pbio7d20.dat). A demanda (D), o custo do óleo externo (v_cost) e a produtividade (gama) 
são a média ponderada dos três cenários (0,2·S1 + 0,5·S2 + 0,3·S3). Os demais parâmetros ficam iguais.

- WS: 3 arquivos por instância (det_ws_i_s1.dat, det_ws_i_s2.dat e det_ws_i_s3.dat).
Cada um usa D, v_cost e gama de um único cenário. No total são 20 arquivos de EV e 60 de WS.
"""
import re

probs = (0.2, 0.5, 0.3)

def converter_instancia(i):
    with open(f"pbio7e{i}.dat", "r", encoding="utf-8") as f:
        texto = f.read()

    # 1. Extração correta de D (indexado por T, S)
    d_matches = re.findall(r'\[(\d+),\s*\*\]\s*:=\s*S1\s+([\d.]+)\s+S2\s+([\d.]+)\s+S3\s+([\d.]+)', texto)
    D_dict = {int(t): (float(s1), float(s2), float(s3)) for t, s1, s2, s3 in d_matches[:24]}

    # 2. Extração correta de v_cost (indexado por T, S)
    v_matches = re.findall(r'\[(\d+),\s*\*\]\s*:=\s*S1\s+([\d.]+)\s+S2\s+([\d.]+)\s+S3\s+([\d.]+)', texto)
    # Pega os 24 últimos para v_cost
    v_dict = {int(t): (float(s1), float(s2), float(s3)) for t, s1, s2, s3 in v_matches[24:48]}

    # 3. Extração correta de gama (indexado por P, M, T, S)
    gama_matches = re.findall(r'\[([\w_]+),\s*([\w_]+),\s*(\d+),\s*\*\]\s*:=\s*S1\s+([\d.]+)\s+S2\s+([\d.]+)\s+S3\s+([\d.]+)', texto)
    gama_dict = {(p, m, int(t)): (float(s1), float(s2), float(s3)) for p, m, t, s1, s2, s3 in gama_matches}

    # Remove seções estocásticas do texto base para sobrar apenas os parâmetros determinísticos/estruturais
    texto_det = re.sub(r'set\s+S\s*:=.*?;', '', texto, flags=re.DOTALL)
    texto_det = re.sub(r'param\s+pi\s*:=.*?;', '', texto_det, flags=re.DOTALL)
    texto_det = re.sub(r'param\s+D\s*:=.*?;', '', texto_det, flags=re.DOTALL)
    texto_det = re.sub(r'param\s+v_cost\s*:=.*?;', '', texto_det, flags=re.DOTALL)
    texto_det = re.sub(r'param\s+gama\s*:=.*?;', '', texto_det, flags=re.DOTALL)
    texto_det = re.sub(r'\bend\s*;', '', texto_det).strip()

    def salvar_dat(nome_arquivo, D_vals, v_vals, gama_vals):
        # Formato D para determinístico: param D := 1 val1 2 val2 ... ;
        bloco_d = "param D :=\n    " + " ".join([f"{t} {D_vals[t]}" for t in range(1, 25)]) + ";\n\n"

        # Formato v_cost para determinístico: param v_cost := 1 val1 2 val2 ... ;
        bloco_v = "param v_cost :=\n    " + " ".join([f"{t} {v_vals[t]}" for t in range(1, 25)]) + ";\n\n"

        # Formato gama para determinístico: param gama := [polo, mat, t] valor ... ;
        linhas_g = [f"    [{p}, {m}, {t}] {gama_vals[(p, m, t)]}" for (p, m, t) in gama_vals.keys()]
        bloco_g = "param gama :=\n" + "\n".join(linhas_g) + ";\n\nend;\n"

        with open(nome_arquivo, "w", encoding="utf-8") as out:
            out.write(texto_det + "\n\n" + bloco_d + bloco_v + bloco_g)

    # A) Arquivo EV (Média ponderada 0.2, 0.5, 0.3)
    D_ev = {t: round(sum(probs[k] * D_dict[t][k] for k in range(3)), 4) for t in range(1, 25)}
    v_ev = {t: round(sum(probs[k] * v_dict[t][k] for k in range(3)), 4) for t in range(1, 25)}
    gama_ev = {key: round(sum(probs[k] * vals[k] for k in range(3)), 4) for key, vals in gama_dict.items()}
    salvar_dat(f"pbio7d{i}.dat", D_ev, v_ev, gama_ev)

    # B) Arquivos dos cenários individuais S1, S2, S3 (para o WS)
    for idx_s in range(3):
        D_s = {t: D_dict[t][idx_s] for t in range(1, 25)}
        v_s = {t: v_dict[t][idx_s] for t in range(1, 25)}
        gama_s = {key: vals[idx_s] for key, vals in gama_dict.items()}
        salvar_dat(f"det_ws_{i}_s{idx_s+1}.dat", D_s, v_s, gama_s)

# Recria todos os .dat limpos para as 20 instâncias
for i in range(1, 21):
    converter_instancia(i)

print("Conversão corrigida concluída com sucesso! Os arquivos .dat determinísticos agora estão no formato exato esperado pelo modelo.")
