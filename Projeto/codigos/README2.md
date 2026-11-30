<h1 align="center" style="font-weight: bold;">Códigos</h1>

Códigos em Python que geram as instâncias, resolvem os modelos com o GLPK e calculam os indicadores VSS e VEIP. Devem ser executados **na ordem**, porque os últimos usam arquivos criados pelos primeiros.

## 📝 Geração das Instâncias

A partir de estudos e pesquisas sobre métodos de geração de instâncias, foi desenvolvido um script integrado em **Python** capaz gerar dinamicamente arquivos de dados e acionar o **GLPK** de forma automatizada, foram gerados 20 instâncias para cada modelo.

---

Os códigos geram automaticamente os arquivos de dados (`.dat`) e acionam o GLPK para resolver cada um. Foram geradas **20 instâncias** para cada modelo, em três portes, para testar a capacidade computacional do modelo. O fator de escala multiplica as demandas e as capacidades da rede.

| Porte | Instâncias | Fator de escala |
|---|---|---|
| Pequeno | 1 a 6 | 0,6 |
| Médio | 7 a 14 | 1,0 (referência) |
| Grande | 15 a 20 | 1,4 |

Os valores que variam entre as instâncias são gerados com a biblioteca `random`. A semente é fixada com `random.seed(42)`, de modo que a mesma execução gera sempre as mesmas instâncias.

## ⚙️ O que cada código faz

### 1. `1_gera_resolve_estocastico.py`

Cria o modelo estocástico e as 20 instâncias, com os cenários S1, S2 e S3 (probabilidades 0,2, 0,5 e 0,3), e resolve cada instância com o GLPK. Para cada instância, o código:

1. calcula os parâmetros de acordo com o fator de escala do porte;
2. escreve o arquivo de dados `instancia_v7_i.dat`;
3. chama o GLPK pela linha de comando, por meio do `subprocess`:

```bash
glpsol -m pbio_estocastico_v7.mod -d instancia_v7_i.dat
```

* **Gera:** `pbio_estocastico_v7.mod` e `instancia_v7_1.dat` … `instancia_v7_20.dat`
* **Resultado:** RP (lucro esperado ótimo) de cada instância

### 2. `2_gera_deterministico.py`

Cria o modelo determinístico e as 20 instâncias com um único cenário, e resolve cada instância com o GLPK.

* **Gera:** o modelo determinístico e `instancia_det_1.dat` … `instancia_det_20.dat`
* **Resultado:** lucro ótimo de cada instância

### 3. `3_gera_dados_ev_ws.py`

Cria os arquivos de dados usados no cálculo do EV e do WS.

* **Gera:**
  * `det_ev_1.dat` … `det_ev_20.dat`: dados do EV, com a demanda, o custo do óleo externo e γ iguais à média ponderada dos três cenários
  * `det_ws_i_s1.dat`, `det_ws_i_s2.dat` e `det_ws_i_s3.dat`: um arquivo para cada cenário de cada instância

### 4. `4_calcula_ws.py`

Resolve o modelo determinístico para cada cenário de cada instância, com informação perfeita, e pondera os lucros pelas probabilidades.

* **Usa:** `det_ws_i_s1.dat`, `det_ws_i_s2.dat` e `det_ws_i_s3.dat`
* **Resultado:** WS = 0,2·WS<sub>S1</sub> + 0,5·WS<sub>S2</sub> + 0,3·WS<sub>S3</sub> de cada instância

### 5. `5_calcula_eev_vss_veip.py`

1. Resolve o modelo determinístico com os dados do EV e guarda as decisões de 1º estágio (Z, y<sup>polo</sup> e y<sup>OGR</sup>).
2. Fixa essas decisões no modelo estocástico e resolve de novo. O lucro esperado obtido é o EEV.
3. Calcula VSS = RP − EEV e VEIP = WS − RP.

* **Usa:** `pbio_estocastico_v7.mod`, `pbio_deterministico_v7.mod`, `instancia_v7_i.dat`, `det_ev_i.dat` e `det_ws_i_s1/s2/s3.dat`
* **Resultado:** RP, EV, EEV, WS, VSS e VEIP de cada instância

## 📚 Bibliotecas e Funções Utilizadas

| Biblioteca ou função | Uso |
|---|---|
| `random` | Gera os valores que variam entre as instâncias, como as oscilações de demanda e de preço do biodiesel. A semente é fixada com `random.seed(42)` |
| `round` | Arredonda os valores gerados, evitando problemas de ponto flutuante na escrita dos arquivos `.dat` |
| `subprocess` | Executa o GLPK (`glpsol`) a partir do Python, passando os arquivos de modelo e de dados e recuperando os resultados |
| `os` | Escreve, salva e lê os arquivos de modelo (`.mod`), de dados (`.dat`) e de resultados |
| `shutil` | Verifica se o GLPK está instalado (`shutil.which("glpsol")`) |
| `re` | Localiza valores no texto dos resultados do GLPK |

## ▶️ Como Executar

É preciso ter Python 3 e o GLPK instalados (veja o [README principal](../README.md)). Na pasta principal do repositório:

```bash
python codigos/1_gera_resolve_estocastico.py
python codigos/2_gera_deterministico.py
python codigos/3_gera_dados_ev_ws.py
python codigos/4_calcula_ws.py
python codigos/5_calcula_eev_vss_veip.py
```
