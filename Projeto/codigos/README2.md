<h1 align="center" style="font-weight: bold;">Códigos</h1>

Códigos em Python que geram as instâncias, resolvem os modelos com o GLPK e calculam os indicadores VSS e VEIP. Devem ser executados **na ordem**, porque os últimos usam arquivos criados pelos primeiros.

## 📝 Geração das Instâncias

Os códigos geram automaticamente os arquivos de dados (`.dat`) e acionam o GLPK para resolver cada um. Foram geradas **20 instâncias** para cada modelo, em três portes, para testar a capacidade computacional do modelo. O fator de escala multiplica as demandas e as capacidades da rede.

| Porte | Instâncias | Fator de escala |
|---|---|---|
| Pequeno | 1 a 6 | 0,6 |
| Médio | 7 a 14 | 1,0 (referência) |
| Grande | 15 a 20 | 1,25 |

Os valores que variam entre as instâncias são gerados com a biblioteca `random`. A semente é fixada com `random.seed(42)`, de modo que a mesma execução gera sempre as mesmas instâncias.

## ⚙️ O que cada código faz

### 1. `1_gera_resolve_estocastico.py`

Cria o modelo estocástico e as 20 instâncias, com os cenários S1, S2 e S3 (probabilidades 0,2, 0,5 e 0,3), e resolve cada instância com o GLPK. Para cada instância, o código:

1. calcula os parâmetros de acordo com o fator de escala do porte;
2. escreve o arquivo de dados (`pbio7e1.dat`, `pbio7e2.dat`…);
3. chama o GLPK pela linha de comando, por meio do `subprocess`. Para a instância 1:

```bash
glpsol -m pbio7e.mod -d pbio7e1.dat -o resultado_v7_1.txt
```

* **Gera:** `pbio7e.mod` e `pbio7e1.dat` … `pbio7e20.dat`
* **Resultado:** RP (lucro esperado ótimo) de cada instância

### 2. `2_gera_deterministico.py`

Cria o modelo determinístico e 20 instâncias com um único cenário, em que a demanda e o custo do óleo externo são os do cenário S2, e resolve cada instância com o GLPK.

* **Gera:** `pbio7d.mod` e `instancia_det_1.dat` … `instancia_det_20.dat`
* **Resultado:** lucro ótimo de cada instância

### 3. `3_gera_dados_ev_ws.py`

A partir de cada instância estocástica (`pbio7e1.dat` … `pbio7e20.dat`), cria os arquivos de dados usados no cálculo do EV e do WS.

* **Gera:**
  * `pbio7d1.dat` … `pbio7d20.dat`: dados do EV, com a demanda, o custo do óleo externo e a produtividade agrícola (γ) iguais à média ponderada dos três cenários
  * `det_ws_i_s1.dat`, `det_ws_i_s2.dat` e `det_ws_i_s3.dat`: um arquivo para cada cenário de cada instância

### 4. `4_calcula_ws.py`

Resolve o modelo determinístico (`pbio7d.mod`) para cada cenário de cada instância, com informação perfeita, e pondera os lucros pelas probabilidades. Antes disso, gera de novo o `pbio7d.mod` e os arquivos do EV e do WS, com os mesmos valores do código 3.

* **Usa:** `pbio7e1.dat` … `pbio7e20.dat`
* **Resultado:** WS = 0,2·WS<sub>S1</sub> + 0,5·WS<sub>S2</sub> + 0,3·WS<sub>S3</sub> de cada instância

### 5. `5_calcula_eev_vss_veip.py`

1. Resolve o modelo estocástico (`pbio7e.mod`) e obtém o RP.
2. Resolve o modelo determinístico com os dados do EV (`pbio7d1.dat` … `pbio7d20.dat`) e lê as decisões de 1º estágio (Z, y<sup>polo</sup> e y<sup>OGR</sup>) no relatório do GLPK.
3. Fixa essas decisões no modelo estocástico e resolve de novo. O lucro esperado obtido é o EEV.
4. Resolve o modelo determinístico para cada cenário e calcula o WS.
5. Calcula VSS = RP − EEV e VEIP = WS − RP.

* **Usa:** `pbio7e.mod`, `pbio7d.mod`, `pbio7e1.dat` … `pbio7e20.dat`, `pbio7d1.dat` … `pbio7d20.dat` e `det_ws_i_s1/s2/s3.dat`
* **Resultado:** `tabela_resultados_finais_20_instancias.csv`, com RP, EEV, WS, VSS e VEIP de cada instância

## 📚 Bibliotecas e Funções Utilizadas

| Biblioteca ou função | Uso |
|---|---|
| `random` | Gera os valores que variam entre as instâncias, como as oscilações de demanda e de preço do biodiesel. A semente é fixada com `random.seed(42)` |
| `round` | Arredonda os valores gerados, evitando problemas de ponto flutuante na escrita dos arquivos `.dat` |
| `subprocess` | Executa o GLPK (`glpsol`) a partir do Python, passando os arquivos de modelo e de dados e recuperando os resultados |
| `os` | Escreve, salva e lê os arquivos de modelo (`.mod`), de dados (`.dat`) e de resultados |
| `shutil` | Verifica se o GLPK está instalado (`shutil.which("glpsol")`) |
| `re` | Localiza valores no texto dos arquivos de dados e dos resultados do GLPK |
| `sys` | Lê do terminal quais instâncias o código 5 deve resolver |
| `pandas` | Monta as tabelas de resultados e salva os arquivos `.csv` |

## ▶️ Como Executar

É preciso ter Python 3 e o GLPK instalados (veja o [README principal](../README.md)), além das bibliotecas `pandas`, `numpy` e `matplotlib`:

```bash
pip install pandas numpy matplotlib
```

Na pasta principal do repositório:

```bash
python codigos/1_gera_resolve_estocastico.py
python codigos/2_gera_deterministico.py
python codigos/3_gera_dados_ev_ws.py
python codigos/4_calcula_ws.py
python codigos/5_calcula_eev_vss_veip.py
python codigos/6_gera_graficos.py
```

Os arquivos `.mod` e `.dat` e os relatórios do GLPK são gravados na pasta de onde os códigos são executados.
