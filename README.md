# Agente de IA para Monitoramento de Iluminação Pública

Agente conversacional desenvolvido como parte de um Trabalho de Conclusão de Curso (TCC) em Engenharia da Computação, com foco na aplicação de **Inteligência Artificial, Ciência de Dados e análise de dados de iluminação pública**.

O sistema utiliza um agente baseado em LLM para permitir a consulta e interpretação de dados provenientes de um sistema de telegestão de iluminação pública, disponibilizando as informações por meio de uma interface conversacional.

> **Status:** Em desenvolvimento

---

## 🎯 Objetivo

O projeto tem como objetivo desenvolver um agente capaz de auxiliar na análise de dados de sistemas de iluminação pública, permitindo que informações técnicas e indicadores de desempenho sejam consultados por meio de linguagem natural.

A proposta é combinar:

- Dados de telegestão;
- Técnicas de Ciência de Dados;
- Indicadores de consumo e funcionamento;
- Análise de possíveis anomalias;
- Inteligência Artificial generativa;
- Interface conversacional.

Dessa forma, o usuário poderá realizar perguntas sobre os dados sem precisar executar manualmente consultas ou cálculos.

---

## 💡 Contexto

A iluminação pública gera grandes volumes de dados relacionados ao funcionamento das luminárias, consumo de energia, tempo de operação e localização.

Neste projeto, esses dados são utilizados para analisar aspectos como:

- Consumo real e estimado;
- Desvios de consumo;
- Tempo de funcionamento;
- Potência das luminárias;
- Relação entre tempo ligado e período de escuridão;
- Indicadores de possíveis anomalias;
- Distribuição espacial das luminárias.

O agente tem como função transformar os resultados dessas análises em informações compreensíveis por meio de linguagem natural.

---

## 🏗️ Arquitetura

A arquitetura do projeto está sendo desenvolvida de forma modular:

```text
                    Telegram
                       │
                       ▼
                  Agente Python
                       │
              ┌────────┴────────┐
              │                 │
              ▼                 ▼
           Gemini          Camada de Dados
              │                 │
              │                 ▼
              │             CSV / DuckDB
              │                 │
              └────────┬────────┘
                       ▼
                 Resposta ao usuário
