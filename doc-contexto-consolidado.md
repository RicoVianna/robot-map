# DOCUMENTO DE CONTEXTO CONSOLIDADO

## Projeto: Robot-Map

### Versão: 1.0 — Foco na Fase 1 (MVP)

### Status: Planejamento Aprovado

---

## 1. VISÃO GERAL E OBJETIVO

**Robot-Map** é uma plataforma pessoal de inteligência para oportunidades de contratação pública.

**Objetivo central:** Transformar grande volume de dados públicos em oportunidades relevantes para um fornecedor específico, filtrando e classificando licitações e dispensas eletrônicas focadas em materiais de construção.

**Proposta de valor:** Não mostrar todas as licitações. Mostrar apenas as que podem fazer sentido para o usuário.

**Conceito fundamental (fluxo):**

FONTES PÚBLICAS → COLETA → NORMALIZAÇÃO → CLASSIFICAÇÃO → FILTROS → ANÁLISE DE RELEVÂNCIA → OPORTUNIDADES → ALERTAS

---

## 2. ESCOPO DA FASE 1 — MVP (Prova Técnica)

### O que vamos construir agora:

**Fonte de dados:**
- Apenas PNCP (Portal Nacional de Contratações Públicas) via API pública

**Categoria inicial:**
- Apenas Materiais de Construção (foco em Elétrica, Hidráulica, Ferragens, Ferramentas)

**Região inicial:**
- Apenas Estado de São Paulo

**Modalidades:**
- Apenas Dispensa de Licitação (por valor) e Pregão Eletrônico

**Faixa de valor:**
- Entre R$ 5.000 e R$ 100.000

**Armazenamento:**
- SQLite (banco local simples)

**Formato de entrega:**
- Resultados em arquivo CSV + Alertas por Telegram

**Ambiente de execução:**
- Linux Mint (computador dedicado, rodando 24/7)

### Objetivo da Fase 1:
Provar que o sistema consegue coletar, filtrar e organizar oportunidades reais de forma confiável.

---

## 3. O QUE NÃO FAREMOS NA FASE 1

**Não faremos:**
- Módulo financeiro completo (margem, custos, frete, impostos)
- Módulo de inteligência de preços avançado (histórico, simulação, sugestão de preço)
- Interface PWA completa (dashboard web/mobile)
- Múltiplas fontes de dados (apenas PNCP)
- Múltiplas categorias (apenas materiais de construção)
- Sistema de compatibilidade complexo com explicabilidade detalhada
- Perfis de busca múltiplos
- Análise de lotes/grupos complexa
- Integração com Diários Oficiais, portais estaduais/municipais
- IA complexa para classificação (usaremos regras simples e palavras-chave)

**Faremos depois (Fases 2, 3, 4):**
- Módulo financeiro
- Inteligência de preços
- PWA completa
- Mais fontes
- Mais categorias
- Sistema de compatibilidade avançado

---

## 4. ARQUITETURA SIMPLIFICADA PARA FASE 1

O sistema terá 4 módulos principais:

**Módulo 1 — COLETA ENGINE (PNCP)**
- API pública do PNCP
- Coleta programada (cron job)
- Registro de erros e logs

**Módulo 2 — DATA ENGINE (SQLite)**
- Armazenamento de oportunidades
- Deduplicação básica
- Preservação de dados originais

**Módulo 3 — INTELLIGENCE ENGINE (Simples)**
- Classificação por palavras-chave
- Filtros básicos (valor, região)
- Identificação de categoria

**Módulo 4 — ALERTAS (Telegram)**
- Envio de oportunidades filtradas
- Formato simples e legível

**Separação de responsabilidades:**
- Cada módulo tem responsabilidade clara
- Baixo acoplamento entre módulos
- Fácil de testar e manter
- Preparado para evolução futura

---

## 5. REGRAS DE NEGÓCIO ESSENCIAIS

### 5.1 Unidade Fundamental de Análise

O **ITEM** é a unidade fundamental para análise de produto, quantidade, preço e compatibilidade.

**Estrutura conceitual:**

OPORTUNIDADE
    └── LOTE/GRUPO (quando aplicável)
          └── ITEM
          └── ITEM
          └── ITEM

### 5.2 Categorias Iniciais (Materiais de Construção)

**Elétrica:**
Cabos, Fios, Disjuntores, Interruptores, Tomadas, Conectores, Quadros elétricos, Eletrodutos, Canaletas, Lâmpadas, Luminárias

**Hidráulica:**
Tubos, Conexões, Registros, Válvulas, Torneiras, Sifões, Ralos, Mangueiras, Bombas, Caixas d'água

**Ferragens:**
Parafusos, Porcas, Arruelas, Pregos, Dobradiças, Fechaduras, Cadeados, Suportes

**Ferramentas:**
Chaves, Alicates, Martelos, Furadeiras, Parafusadeiras, Brocas, Discos, Lâminas

### 5.3 Filtros Iniciais

**Valor:**
- Mínimo: R$ 5.000
- Máximo: R$ 100.000

**Região:**
- Estado: São Paulo

**Modalidade:**
- Dispensa de Licitação (Art. 75 da Lei 14.133/2021)
- Pregão Eletrônico

**Tipo de Objeto:**
- Apenas Compra/Fornecimento de Produtos
- Excluir: Obras, Serviços de Engenharia, Projetos

**Situação:**
- Apenas oportunidades ativas (recebendo propostas, aberta, publicada)

### 5.4 Classificação Simplificada

A classificação inicial usará regras simples e palavras-chave, sem IA complexa.

**Exemplo de lógica:** se a descrição contém "tubo" ou "conexão" ou "registro", a categoria é Hidráulica. Se contém "cabo" ou "disjuntor" ou "lâmpada", a categoria é Elétrica.

**Prioridade:** Regra simples e confiável primeiro. IA apenas quando houver necessidade real.

---

## 6. FONTES DE DADOS

### PNCP (Portal Nacional de Contratações Públicas)

**Por que PNCP?**
- API pública oficial e gratuita
- Centraliza informações de contratações públicas
- Dados estruturados e relativamente previsíveis
- Boa documentação

**O que vamos coletar:**
- Identificador da oportunidade
- Número do processo
- Órgão/Unidade compradora
- Modalidade
- Objeto/Descrição
- Valor estimado
- Localização (município/UF)
- Datas (publicação, encerramento)
- Situação
- Link para fonte oficial
- Itens (quando disponíveis)

**O que NÃO vamos coletar na Fase 1:**
- Documentos completos (editais)
- Histórico de preços
- Resultados de disputas
- Informações de fornecedores vencedores

## 7. FORMATO DE ENTREGA (FASE 1)

### 7.1 Arquivo CSV

**Estrutura básica:**

id_oportunidade,orgao,municipio,uf,modalidade,objeto,valor_estimado,data_publicacao,data_encerramento,categoria,classificacao,link_fonte

### 7.2 Alertas por Telegram

**Formato da mensagem:**

🔔 Nova Oportunidade Robot-Map

Órgão: Prefeitura Municipal X
Município: Campinas/SP
Modalidade: Dispensa de Licitação
Objeto: Aquisição de materiais elétricos para manutenção predial
Valor Estimado: R$ 47.800,00
Categoria: Elétrica
Data Encerramento: 25/09/2026

Link: https://pncp.gov.br/...

**Frequência:**
- Alertas em tempo real quando nova oportunidade compatível for encontrada
- Resumo diário às 18h com todas as oportunidades do dia

---

## 8. AMBIENTES DE DESENVOLVIMENTO E OPERAÇÃO

### Ambiente de Desenvolvimento
- **Computador:** Windows
- **Editor:** VS Code
- **Finalidade:** Desenvolver, testar, manter o código

### Ambiente de Operação
- **Computador:** Linux Mint (laptop dedicado)
- **Finalidade:** Executar o robô 24/7
- **Agendamento:** Cron job para coletas programadas
- **Sincronização:** GitHub (repositório privado)

### Fluxo de Sincronização

Windows (desenvolvimento)
    ↓ (git push)
GitHub (repositório)
    ↓ (git pull)
Linux Mint (operação)

---

## 9. PRINCÍPIOS FUNDAMENTAIS

### 9.1 Simplicidade
- Escolher sempre a solução mais simples que resolva corretamente o problema
- Complexidade apenas quando realmente necessária

### 9.2 Organização
- Cada arquivo com responsabilidade clara
- Estrutura previsível e padronizada

### 9.3 Modularidade
- Módulos independentes e com interfaces bem definidas
- Baixo acoplamento

### 9.4 Rastreabilidade
- Preservar dados originais
- Registrar origem de cada informação
- Logs de execução e erros

### 9.5 Transparência
- Não inventar informações
- Quando dado insuficiente, informar claramente
- Explicar decisões do sistema

### 9.6 Evolução Controlada
- Arquitetura preparada para expansão
- Novas funcionalidades adicionadas de forma controlada
- Não reconstruir o sistema a cada nova feature

---

## 10. CRITÉRIOS DE SUCESSO DA FASE 1

A Fase 1 será considerada bem-sucedida quando:

✅ O sistema consegue coletar oportunidades reais do PNCP
✅ Os dados coletados são armazenados corretamente no SQLite
✅ Os filtros funcionam conforme configurado (valor, região, categoria, modalidade)
✅ A classificação por palavras-chave identifica corretamente as categorias
✅ Os alertas chegam pelo Telegram em tempo adequado
✅ O sistema roda automaticamente no Linux Mint (cron job)
✅ Não há duplicação de oportunidades
✅ Os logs registram sucesso e falhas das coletas
✅ O código é organizado, legível e segue os padrões definidos

---

## 11. PRÓXIMOS PASSOS IMEDIATOS

### Passo 1: Configuração do Ambiente
- Verificar Python instalado no Windows
- Configurar VS Code com extensões Python
- Criar estrutura inicial do projeto
- Configurar GitHub (repositório privado)

### Passo 2: Estrutura de Dados
- Definir schema do SQLite
- Criar tabelas básicas (oportunidades, itens, categorias)
- Implementar mecanismo de deduplicação

### Passo 3: Coleta Engine
- Implementar conexão com API do PNCP
- Coletar oportunidades de materiais de construção em SP
- Armazenar no SQLite
- Registrar logs de execução

### Passo 4: Intelligence Engine
- Implementar classificação por palavras-chave
- Aplicar filtros (valor, região, modalidade, tipo de objeto)
- Gerar arquivo CSV com resultados

### Passo 5: Alertas
- Configurar bot do Telegram
- Implementar envio de alertas
- Testar formato da mensagem

### Passo 6: Deploy no Linux Mint
- Configurar ambiente no Linux Mint
- Instalar dependências
- Configurar cron job
- Testar execução automática

---

## 12. DOCUMENTAÇÃO DE REFERÊNCIA

**Constituição de Desenvolvimento (documentos oficiais):**
- 010-filosofia.md
- 020-arquitetura.md
- 021-arquitetura-de-dados.md
- 030-fluxo-de-desenvolvimento.md
- 040-regras-para-ia.md
- 050-padroes-de-codigo.md
- 060-checklist.md

**Documentos de escopo (arquivo histórico):**
- documento-01.docx (esboço inicial v0.1)
- recursos-e-funcionalidades-completo.md (v1.1)
- projeto_motor_inteligencia_oportunidades_publicas.md (versão mais madura)

**Este documento:**
- Versão consolidada e enxuta
- Foco exclusivo na Fase 1 (MVP)
- Base para desenvolvimento nas abas do projeto

---

## 13. RESUMO EXECUTIVO

**O que é Robot-Map:**
Plataforma pessoal de inteligência para oportunidades de contratação pública, focada inicialmente em materiais de construção no estado de São Paulo.

**O que vamos construir na Fase 1:**
Robô que coleta dispensas e pregões do PNCP, filtra por critérios específicos (valor, região, categoria), classifica por palavras-chave e envia alertas pelo Telegram.

**O que NÃO vamos construir agora:**
Módulo financeiro, inteligência de preços avançada, PWA completa, múltiplas fontes, múltiplas categorias.

**Como vamos construir:**
Seguindo rigorosamente a constituição de desenvolvimento (010-060), com código organizado, modular, simples e rastreável.

**Quando consideraremos a Fase 1 concluída:**
Quando o robô coletar, filtrar e alertar oportunidades reais de forma confiável, rodando automaticamente no Linux Mint.

---

**Fim do Documento de Contexto Consolidado — Robot-Map**
