<h1 align="center" style="font-weight: bold;">TCC PBio 💻</h1>

<p align="center">
  <b>UMA ABORDAGEM POR PROGRAMAÇÃO ESTOCÁSTICA PARA O S&OP DA CADEIA PRODUTIVA DE BIOCOMBUSTÍVEIS</b>
</p>

Este repositório contém a modelagem computacional desenvolvida para o **Trabalho de Conclusão de Curso (TCC)** no curso de **Engenharia de Produção** da **Universidade Federal de Minas Gerais (UFMG)**.

O projeto tem como foco o planejamento tático da cadeia de suprimentos de biodiesel da **Petrobras Biocombustível (PBio)** em Minas Gerais, no contexto do **S&OP (Sales and Operations Planning)**. O modelo apoia decisões sobre o mix de matérias-primas, a abertura de polos de produção agrícola e a contratação de redes de coleta de óleos e gorduras residuais (OGR) quando a demanda e os custos são incertos.

## 👥 Autoria e Orientação

* **Autoras:** Gabriela dos Santos Novaes Rocha e Maria Eduarda Mendes Sabino Alves
* **Orientador:** Prof. João Flávio de Freitas Almeida
* **Coorientador:** Prof. Bráulio Frances Barcelos
* **Instituição:** Universidade Federal de Minas Gerais (UFMG) | Departamento de Engenharia de Produção (DEP)

## 🎯 Objetivo do Projeto

Desenvolver um modelo de **programação linear inteira mista (PLIM) estocástica de dois estágios** que maximize o lucro esperado da cadeia de suprimentos de biodiesel da PBio, e avaliar o ganho de considerar a incerteza nas decisões de planejamento.

## 🧮 O Modelo

* **Horizonte:** 24 períodos mensais.
* **Zonas produtoras (P):** polo Norte de Minas e polo Semiárido.
* **Fontes de OGR (R):** rede de catadores de Montes Claros e rede urbana.
* **Matérias-primas (M):** soja, algodão, macaúba, girassol e nabo forrageiro.
* **Cenários:** S1, S2 e S3, com probabilidades 0,2, 0,5 e 0,3. A demanda, o custo do óleo externo e a produtividade agrícola (γ) variam entre os cenários.
* **Objetivo:** maximizar o lucro esperado, considerando as receitas de biodiesel, dos coprodutos (farelo e glicerina) e dos créditos de carbono (CBIOs).

**Decisões de 1º estágio** (tomadas antes de conhecer o cenário):

| Variável | Significado |
|---|---|
| Z<sub>p,m,t</sub> | Área cultivada com a matéria-prima *m* na zona *p* no período *t* (ha) |
| y<sup>polo</sup><sub>p,t</sub> | 1 se o polo da zona *p* está aberto no período *t*; 0, caso contrário |
| y<sup>OGR</sup><sub>r,t</sub> | 1 se a rede de OGR *r* está contratada no período *t*; 0, caso contrário |

**Decisões de 2º estágio** (definidas para cada cenário ω): fluxos de matéria-prima e de OGR, compra de óleo externo, produção, vendas e estoque.

## 📊 Cálculos

| Indicador | Como é obtido |
|---|---|
| **RP** | Lucro esperado ótimo do modelo estocástico |
| **EV** | Lucro do modelo determinístico com os parâmetros incertos substituídos pela média ponderada dos cenários |
| **EEV** | Lucro esperado do modelo estocástico com as decisões de 1º estágio fixadas nos valores da solução do EV |
| **WS** | Média ponderada dos lucros obtidos resolvendo cada cenário com informação perfeita: WS = 0,2·WS<sub>S1</sub> + 0,5·WS<sub>S2</sub> + 0,3·WS<sub>S3</sub> |
| **VSS** | VSS = RP − EEV: ganho de usar o modelo estocástico em vez do determinístico com valores médios |
| **VEIP** | VEIP = WS − RP: referência teórica do ganho que se teria sabendo de antemão qual cenário vai ocorrer |

Foram geradas **20 instâncias**, em três portes (pequeno, médio e grande), para testar a capacidade computacional do modelo.

## ▶️ Como Executar

**Requisitos:** Python 3, GLPK (com o comando `glpsol` disponível no terminal) e as bibliotecas `pandas`, `numpy` e `matplotlib`:

```bash
pip install pandas numpy matplotlib
```

Na pasta **códigos**, execute os códigos na ordem:

```bash
python Projeto/codigos/1_gera_resolve_estocastico.py
python Projeto/codigos/2_gera_deterministico.py
python Projeto/codigos/3_gera_dados_ev_ws.py
python Projeto/codigos/4_calcula_ws.py
python Projeto/codigos/5_calcula_eev_vss_veip.py
python Projeto/codigos/6_gera_graficos.py
```

## 📁 Estrutura do Repositório

```text
📁 TCC--Gabriela-Novaes-e-Maria-Eduarda-Mendes
├── 📄 README.md
└── 📁 Projeto
    ├── 📁 Modelo Estocástico
    │   ├── pbio7e.mod                      # Modelo estocástico de dois estágios (RP e EEV)
    │   └── pbio7e1.dat … pbio7e20.dat      # 20 instâncias com os cenários S1, S2 e S3
    ├── 📁 Modelo Determinístico
    │   ├── pbio7d.mod                      # Modelo determinístico (EV e WS)
    │   └── pbio7d1.dat … pbio7d20.dat      # Dados do EV (média ponderada dos cenários)
    └── 📁 codigos
        ├── 📄 README.md                    # Descrição de cada código
        ├── 1_gera_resolve_estocastico.py
        ├── 2_gera_deterministico.py
        ├── 3_gera_dados_ev_ws.py
        ├── 4_calcula_ws.py
        ├── 5_calcula_eev_vss_veip.py
        └── 6_gera_graficos.py
```
