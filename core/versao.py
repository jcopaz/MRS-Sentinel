# core/versao.py — Versão única do MRS Sentinel (SemVer: MAJOR.MINOR.PATCH)
#
# Fonte única — antes existiam 2 constantes "APP_VERSION" hardcoded e
# desincronizadas (auth/login.py e modules/home.py) mais uma terceira
# string solta em modules/admin_panel.py, nenhuma delas mudando a cada
# release. Daqui pra frente, todo commit que muda comportamento do app
# bump essa versão — mesmo critério já adotado no Gestão_OS/SGO
# Eletroeletrônica (regra de mercado, mas com MAJOR mais abrangente que o
# SemVer clássico):
#   PATCH: correção pontual sem mudar comportamento/fluxo — bugfix, texto,
#          cor, espaçamento, digitação.
#   MINOR: funcionalidade nova mas compatível com o que já existia — toggle,
#          filtro, opção nova num formulário já existente.
#   MAJOR: tela/aba nova, reorganização de fluxo, correção de segurança,
#          correção de integridade de dado, ou mudança de schema de banco —
#          qualquer coisa que mude COMO uma funcionalidade inteira funciona.
#   Se um commit mistura tipos, sobe pelo nível MAIS ALTO presente.
#
# 2.0.0 (2026-08-25): sessão com telas novas (seleção de Gerência Geral,
# dashboard genérico pras 4 gerências novas), 4 schemas de banco novos,
# correção de bug de sessão Auth compartilhada entre usuários e correção
# de integridade de dado (notas de Barão de Juparanã caindo na gerência
# errada) — MAJOR pela própria regra acima.
# 2.0.1 (2026-08-25): corrige NameError em core/parser.py — import de
# COORDENACAO_REALOCADA esquecido no commit do 2.0.0, quebrava todo upload.
# 2.0.2 (2026-08-25): auth/login.py::_autenticar mostra o erro real do
# Supabase em vez da mensagem genérica — diagnóstico temporário pra achar
# por que login com senha confirmada correta (testada via curl direto no
# Supabase) falhava pelo app. Reverter a mensagem amigável depois.
# 3.0.0 (2026-08-25): correção de segurança — RLS estava ligado na tabela
# usuarios sem nenhuma policy pra chave anon (achado real: linha existia
# no banco mas a chave anon usada pelo app sempre via lista vazia, é a
# causa raiz do login travado do Julio), corrigido com
# schema_usuarios_rls.sql. Reverte também o diagnóstico temporário do
# 2.0.2, que expunha em texto se um e-mail/matrícula existe no sistema e
# o erro cru do Supabase — voltou a mostrar só a mensagem genérica. MAJOR
# pela própria regra acima (correção de segurança).
# 3.1.0 (2026-08-25): Painel Admin ganha "Excluir Definitivamente" usuário
# (apaga de usuarios + Supabase Auth, bloqueia com erro claro se o
# usuário já tiver upload/log vinculado) — funcionalidade nova compatível
# com o que já existia (desativar continua igual). MINOR.
# 3.2.0 (2026-08-28): filtro novo "Tipo de anomalia" (código + descrição,
# mais granular que Família de defeito) abaixo dele nos filtros de
# atributo; ranking de Ativo da aba Unifilar passa a usar os campos
# linha/ativo já decodificados do TPLNR (rótulo "AMV 22 — Linha 2" em vez
# do TPLNR bruto abreviado) — é o "Unifilar de Ativo" pedido por um
# técnico na apresentação da ferramenta. Funcionalidade nova/melhorada
# compatível com o que já existia. MINOR.
# 3.3.0 (2026-08-28): "Unifilar de Ativo" de verdade — gráfico de bolhas
# no eixo de KM (igual ao Unifilar principal, eixo alinhado), mas cada
# bolha é um Ativo específico em vez de um trecho de KM, respeitando o
# mesmo recorte de Ramal/Trecho/KM já filtrado. Complementa o ranking em
# barras adicionado no 3.2.0 — agora dá pra ver visualmente ONDE no KM os
# ativos problemáticos se concentram, não só a lista ordenada. MINOR.

# 3.4.0 (2026-08-28): "Unifilar de Ativo" ganha modo Dual (topo=Abertas,
# base=Concluídas), espelhando o mesmo modo do Unifilar por KM — antes
# misturava tudo numa linha só, o que escondia a comparação entre o que
# ainda está pendente e o que já foi atuado no mesmo ativo. MINOR.

# 3.4.1 (2026-08-28): corrige vazamento de conexao HTTP em
# criar_cliente_auth_temporario() (auth/login.py) -- cada tentativa de
# login criava um client novo e nunca fechava; sob varios logins
# seguidos (comum numa depuracao), acumulava conexoes abertas no
# processo ate faltar recurso pra chamadas nao relacionadas (ex.: "Erro
# ao buscar notas: [Errno 11] Resource temporarily unavailable"). Nova
# fechar_cliente_temporario() em database/client.py, chamada num
# finally. PATCH -- bugfix, sem mudar comportamento esperado.

# 3.5.0 (2026-08-28): Unifilar de Ativo agora responde ao zoom do Unifilar
# por KM -- arrastar o slider (ou dar scroll) no grafico principal
# estreita automaticamente o recorte de KM do grafico de Ativo logo
# abaixo, sem precisar de nenhum filtro manual novo. Usa o suporte a
# eventos do streamlit-echarts (events={"datazoom": ...}) pra capturar o
# zoom do lado do JS e devolver pro Python, guardado em session_state
# pra sobreviver a reruns de outra origem. Cada zoom dispara um rerun do
# Streamlit -- pode ficar um pouco mais lento durante o arrasto continuo
# do slider, sem jeito simples de evitar com essa biblioteca; reportar
# se sentir lentidao real de uso. MINOR (funcionalidade nova compativel).

# 3.6.0 (2026-08-28): Repaginação UI/UX + Responsividade. Nasce o DESIGN
# SYSTEM único (core/tema.py) — fim das cópias de COR_PRIMARIA/COR_CRIT/... que
# viviam duplicadas em 7 arquivos (mesmo problema de "fonte única" que motivou
# core/versao.py e core/glossarios.py). Nasce a camada de UI global
# (core/ui_global.py): CSS GLOBAL RESPONSIVO injetado 1x em app.py (@media pra
# tablet<=1200px e mobile<=768px; grid fluida de KPIs 4->2->1 colunas;
# tipografia com clamp()), helper altura_responsiva() pra trocar os 34
# height="XXXpx" fixos por altura relativa a vh, e o componente reutilizável
# radar-pulse (pulso + anel concentrico) que leva o "DNA do Unifilar" pros KPIs
# e Alertas SEM tocar em components/unifilar.py (que segue INTOCADO, a pedido
# do Julio). components/kpi_card.py e modules/alertas.py repaginados (hover
# elevado, fade-up, KPI de criticidade pulsa quando >=40%, barra de severidade
# animada nos alertas criticos). Auditoria: antes havia @media=0 no projeto
# inteiro. Nenhuma mudanca de schema, RBAC, filtros ou logica de negocio —
# so estilo/UX. MAJOR pela propria regra (reorganizacao de fluxo visual +
# nova camada de app), MINOR no espirito (100% retrocompativel, APIs publicas
# preservadas). Adotado 3.6.0 (MINOR) por ser aditivo e nao quebrar nada.

# 3.6.1 (2026-08-29): corrige o zoom do Unifilar por KM nunca "pegar" no
# Unifilar de Ativo (relatado pelo Julio: "nao esta sendo responsivo").
# Causa raiz real: a cada rerun, o dataZoom do grafico principal era
# remontado do zero SEM start/end explicitos -- o ECharts entao resetava
# visualmente o zoom pra 0-100%, o que disparava um NOVO evento "datazoom"
# (0-100%) que sobrescrevia em session_state o zoom que o usuario tinha
# acabado de aplicar. O zoom "brigava" com o proprio rerun e nunca ficava
# de pe. Corrigido persistindo start/end (lidos de session_state) no
# dataZoom do grafico principal a cada remontagem -- validado em runtime
# via AppTest com um stub de streamlit_echarts (2 fases: sem zoom salvo =
# 0/100, com zoom salvo = 20/60 refletido na remontagem). PATCH -- bugfix,
# sem mudar comportamento esperado (o pedido original do zoom sincronizado
# ja tinha sido feito no 3.5.0; aqui so' conserta o que estava quebrado).

# 3.7.0 (2026-08-29): "Unifilar de Ativo" redesenhado de bolhas pra BARRAS
# ESPELHADAS por KM (ideia do Julio, validada com protótipos comparativos
# antes de codar -- 4 alternativas avaliadas: treemap, ranking em barras,
# bolhas com jitter, e a escolhida). Bolhas se atropelavam quando varios
# ativos ficavam proximos no KM (mesmo bug que motivou a correcao 3.6.1);
# agora cada ativo vira 1 par de barras de largura FIXA que "empurra" a
# vizinha (dodge horizontal em KM, ver docstring de render_unifilar_ativo)
# em vez de se sobrepor. Modo Dual: topo = score das notas Abertas
# (cresce a partir da linha "Via Abertas"), base = score das Concluidas
# (espelhado, cresce a partir da linha "Via Concluidas") -- mesmo criterio
# de score/cor/cronico/top-10% do resto do Unifilar. Nome do ativo agora
# fica numa etiqueta na faixa vazia ENTRE as duas linhas de referencia
# (nao mais flutuando em cima da bolha/barra). construir_serie_unifilar_
# ativo() ganhou 3 colunas novas em `agreg` (tooltipHTML/is_top/is_cronico)
# -- aditivo, pn/pp/pc do retorno original preservados intactos. Testado
# em runtime via AppTest (dual/empilhado/vazio, dodge com ativos a 20-50m
# de distancia, deteccao de hotspot) e a regressao do fix 3.6.1 (zoom
# sincronizado) re-confirmada intacta. MINOR (repaginação de uma
# visualização existente, comportamento geral e API preservados).

# 3.8.0 (2026-08-30): performance -- Julio relatou o site "muito pesado e
# demorado" no celular, principalmente no Unifilar, a ponto de nao
# conseguir usar. Causa raiz real: st.tabs() executa o codigo Python de
# TODAS as abas em TODO rerun -- so' esconde a inativa via CSS (limitacao
# conhecida do Streamlit, nao bug). Sem isolamento, mexer num widget
# dentro de UMA aba (ex.: o slider de KM do Unifilar) recalculava as
# outras 6 abas inteiras a cada interacao -- KPIs, Visao Gerencial,
# Heatmap, Ranking, Temporal e Inteligencia EE, cada uma com varios
# graficos ECharts/Plotly. No celular isso travava a tela.
#   - modules/gerencia_dashboard.py e modules/gerencia_geral.py: as 7
#     abas de cada tela viram @st.fragment (funcao aninhada, mesmo padrao
#     ja usado com sucesso nos rankings de components/unifilar.py e nos 6
#     fragments de components/inteligencia_ee.py -- nao inventei nada
#     novo, generalizei o que ja funcionava). Interagir com um widget de
#     UMA aba agora reage sozinho, sem recalcular as outras 6.
#   - components/unifilar.py: render_tabela_completa_unifilar() tambem
#     virou @st.fragment (o seletor "Mostrar" nao recalcula mais o
#     grafico de KM/Ativo/rankings acima); Excel/CSV do recorte
#     exportavel agora sao cacheados por conteudo (_gerar_excel_unifilar/
#     _gerar_csv_unifilar, st.cache_data) -- antes eram regerados do zero
#     em TODO rerun da aba, mesmo sem ninguem clicar em baixar.
#   - Filtro de "Abertura da Nota" (components/filtros.py) e periodo do
#     RASF (components/inteligencia_ee.py) agora comecam no ANO VIGENTE
#     (1o/jan do ano corrente) em vez do historico completo desde 2018 --
#     menos dado processado por padrao em toda tela (KPIs, graficos,
#     export), some sozinho ano que vem (deriva de date.today().year).
#     Gerencia nova (nota mais antiga posterior ao 1o/jan) cai pra data
#     real, nunca abre um recorte padrao vazio; quem quiser ver anos
#     anteriores ajusta o filtro manualmente.
#   Limitacao de teste registrada: o harness AppTest usado pra validar
#   este projeto NAO simula fragment-only-rerun (sempre reexecuta o
#   script inteiro a cada .run(), confirmado com um teste minimo
#   dedicado) -- entao a reducao de reprocessamento em si so' e'
#   confirmavel no navegador real, nao neste sandbox. O que FOI validado
#   em runtime: os fluxos completos de render_gerencia() e
#   render_gerencia_geral() (14 abas fragmentadas) rodam ponta a ponta
#   sem excecao com dados sinteticos e as funcoes de render REAIS (nao
#   mockadas); os 3 cenarios do novo default de data (historico desde
#   2018, gerencia nova, sem coluna data_nota) e o efeito real do filtro
#   RASF; e as regressoes de zoom sincronizado (3.6.1) e barras
#   espelhadas (3.7.0) continuam intactas. MAJOR -- reorganizacao de
#   fluxo de execucao que atinge as 14 abas das duas telas principais do
#   app (regra de versionamento: reorganizacao de fluxo = MAJOR, mesmo
#   sem quebrar nenhuma API publica nem comportamento visivel esperado).

# 3.9.0 (2026-08-30): performance, parte 2 -- @st.fragment sozinho só
# controla ONDE um rerun acontece; não impede que o trabalho seja refeito
# quando o fragmento é RE-CHAMADO pelo pai (não pelo próprio widget dele).
# Fechando essa lacuna:
#   - components/visao_gerencial.py: as 7 seções (Criticidade, Status
#     Ordem, Tipo de Inspeção, Código de Anomalia, Notas por Período,
#     Planejado×Realizado, Quadro Resumo) viram @st.fragment cada uma
#     (mesmo achado que motivou o 3.8.0: mexer no drill-down de período
#     ou no "mostrar N" do Quadro Resumo recalculava as outras 6 seções
#     inteiras). Cada seção também ganha uma função _calc_*() cacheada
#     (st.cache_data) separada da renderização -- agora, mesmo quando o
#     fragmento PAI (a aba inteira) re-invoca as 7 seções por outro
#     motivo, o cálculo pesado (groupby/pivot/opt do ECharts) só roda de
#     novo se o conteúdo real mudou.
#   - components/heatmap.py: mesmo tratamento nas 3 funções (heatmap,
#     ranking de pátio, série temporal) -- aqui sem fragment extra (cada
#     uma já É uma aba inteira), só separação cálculo/render + cache.
#   - components/unifilar.py: _bar_empilhado_ranking() (usada pelos 3
#     rankings, já fragmentados desde antes) ganha o mesmo tratamento —
#     _calc_ranking() cacheado.
#   - core/exportacao.py (novo): gerar_excel_bytes()/gerar_csv_bytes()
#     cacheados, fonte única -- substituem os helpers duplicados que o
#     3.8.0 tinha criado só dentro de unifilar.py; agora reusados também
#     no Quadro Resumo de visao_gerencial.py (fim da duplicação).
#   - modules/gerencia_dashboard.py: o card de cabeçalho ("Gerência X —
#     Coordenações...") ganha uma linha com o período de Abertura da Nota
#     realmente aplicado (e uma nota de que o RASF tem filtro de período
#     próprio, mesmo padrão de ano vigente) -- pedido do Julio pra deixar
#     explícito de que dia a que dia são as notas mostradas, ainda mais
#     relevante depois do default de "ano vigente" do 3.8.0.
#   Testado em runtime: os 11 _calc_*() novos (7 de visao_gerencial + 3 de
#   heatmap + 1 de unifilar) chamados 2x com o mesmo df/parâmetros dão
#   resultado idêntico e não lançam exceção (cache-safe); os fluxos
#   completos de render_gerencia()/render_gerencia_geral() (agora com as
#   7 seções internas também fragmentadas) continuam rodando ponta a
#   ponta sem exceção; regressões de zoom (3.6.1) e barras espelhadas
#   (3.7.0) re-confirmadas intactas. Mesma limitação de teste do 3.8.0
#   registrada lá: o AppTest não simula fragment-only-rerun -- a redução
#   de reprocessamento em si só é confirmável no navegador real. MINOR --
#   aditivo (funções _calc_*/módulo exportacao.py novos, nenhuma API
#   pública das telas mudou de assinatura).

# 3.9.1 (2026-08-30): corrige etiquetas do Unifilar de Ativo se
# sobrepondo em produção (print real do Julio: nomes de ativo colidindo
# na faixa central com muitos ativos próximos no KM). Causa raiz: o
# "dodge" horizontal (3.7.0) só garantia espaço pra largura da BARRA
# (16px) — a largura real da ETIQUETA (que varia com o tamanho do nome,
# ex. "AMV 334S — Linha 1" bem mais larga que "AMV 1") nunca entrava na
# conta. Corrigido do mesmo jeito que gráficos de barra comuns resolvem
# esse problema (o Julio trouxe um exemplo): nome do ativo virou texto
# ROTACIONADO A 55°, não mais uma etiqueta com caixa branca — texto na
# diagonal ocupa bem menos largura horizontal por ativo. Isso permitiu
# afinar a barra (16px -> 10px) e reduzir o espaçamento mínimo do dodge
# (pedido do próprio Julio: "assim também dá pra diminuir o espaçamento
# entre as barras") sem voltar a sobrepor. Crônico virou um ponto roxo
# (era borda da caixa); a altura total do gráfico cresceu (620px dual /
# 360px empilhado, era 460/320) pra sobrar espaço vertical pro texto
# diagonal sem encostar na barra da via oposta — estimativa sem medição
# real de texto (sem navegador neste ambiente); nomes muito longos podem
# ainda pedir mais altura, a confirmar com o Julio olhando ao vivo.
# Testado em runtime: 8 ativos com nomes longos a 20m de distância entre
# si — todos os rótulos com rotate=55/position=bottom confirmados, dodge
# recalculado com o novo espaçamento mínimo (16px equiv.) continua
# garantindo que nenhum par de barras fica mais perto que isso; teste de
# regressão do 3.7.0 (dual/empilhado/vazio) e do 3.6.1 (zoom sincronizado)
# re-confirmados intactos após ajustar a constante de espaçamento
# hardcoded que o teste antigo tinha. PATCH -- ajuste visual pontual,
# mesmo comportamento/API, corrige bug real de sobreposição.

# 3.9.2 (2026-08-30): ajuste fino do Unifilar de Ativo a partir de print
# real (Julio, mesmo dia): hot-spot crônico virou uma AURA ROXA em volta
# da BARRA (retângulo vazado com brilho, mesma linguagem do anel roxo do
# Unifilar por KM — _serie_anel_cronico), substituindo o pontinho ao lado
# do nome da v3.9.1, que era sutil demais pra notar e usava uma cor
# neutra (#cbd5e1) que em telas pequenas lia como "meio roxo" pra
# QUALQUER ativo, cronico ou não — daí a pergunta certeira do Julio
# ("não deveria ser roxo piscante..."). Nome do ativo cronico também fica
# na cor roxa (reforço). Barra ficou ainda mais fina (10px -> 7px) e o
# espaçamento mínimo do dodge encolheu de novo (pedido do Julio: "diminuir
# ainda mais o espaçamento entre as barras") — o rótulo rotacionado a 55°
# (3.9.1) segue absorvendo a folga que a barra fina não precisa mais.
# Testado em runtime: aura aparece só no ativo com is_cronico=True (não
# no vizinho sem), maior em largura E altura que a própria barra, cor
# roxa correta; nome do ativo cronico com label.color roxo, do não-cronico
# com a cor normal; regressões de zoom, barras (dual/empilhado/vazio) e
# rótulo rotacionado re-confirmadas intactas após atualizar a constante
# de espaçamento hardcoded nos testes. PATCH -- ajuste visual pontual.

# 4.0.0 (2026-08-30): "Modo TV" -- tela nova pra reproduzir em loop numa
# TV/monitor parado (pedido do Julio, coordenador de Jundiaí: TV parada na
# coordenação, conectada por HDMI a um PC/notebook, mostrando as notas e o
# Unifilar do trecho sem ninguém mexer em nada).
#   - modules/modo_tv.py (novo): 3 slides (KPIs, Unifilar completo, Ranking
#     de hot-spots por pátio) girando sozinhos a cada 25s, fixo em
#     Gerência SP / Centro de Trabalho CIJN (Jundiaí). Sidebar e todo
#     controle interativo (sliders, radios, tabela, downloads) escondidos
#     via CSS -- é só pra assistir. Fundo escuro + fonte maior, pra
#     leitura de longe.
#   - O loop NÃO recarrega a página: o login deste app vive só em
#     st.session_state, sem cookie/token persistente (auth/session.py) --
#     um location.reload()/navegação JS derrubaria a sessão a cada troca
#     de slide. Em vez disso, time.sleep()+st.rerun() DENTRO da mesma
#     sessão -- login sobrevive, sessão fica aberta indefinidamente no
#     navegador do PC conectado à TV.
#   - RBAC (pedido do Julio): acesso restrito a admin por enquanto. Campo
#     novo 'acesso_tv' em usuarios (database/schema_modo_tv.sql, rodar
#     manualmente no Supabase) + checkbox "📺 Acesso ao Modo TV" no Painel
#     Admin (criar E editar usuário) -- já pronto pra delegar acesso a uma
#     conta dedicada de kiosk no futuro sem dar admin completo pra ela
#     (auth/permissions.py::can_access_modo_tv: admin sempre acessa,
#     outro perfil só com o campo marcado). Botão "📺 Modo TV" na sidebar
#     só aparece pra quem tem acesso.
#   Limitação consciente desta v1: render_unifilar() hoje é uma função só
#   (gráfico de KM + de Ativo + rankings + tabela) sem como pedir "só uma
#   parte" sem duplicar lógica interna arriscada -- por isso "Unifilar por
#   KM" e "Unifilar de Ativo" saíram como 1 slide só ("Unifilar completo"),
#   não 2 separados como as outras opções pedidas. Documentado no próprio
#   módulo; separar em slides distintos fica pra uma iteração futura se
#   fizer falta na prática.
#   Testado em runtime: guard bloqueia usuário sem 'acesso_tv' (st.error
#   visível, sem renderizar nada do painel) e libera usuário comum COM o
#   campo marcado e admin SEM o campo; filtro de centro_trab=='CIJN'
#   confirmado (exclui nota de outro centro no dataset de teste); CSS
#   injetado; giro de slide confirmado 0->1->2->0 ao longo de rodadas
#   sucessivas (parâmetro _loop=False criado só pra teste -- o AppTest
#   processa st.rerun() de forma síncrona dentro da MESMA chamada,
#   diferente do navegador real que faz round-trip de rede a cada rerun;
#   sem esse parâmetro o teste entrava em loop infinito). MAJOR pela
#   própria regra (tela nova + mudança de schema de banco), mesmo sendo
#   100% aditiva e com RBAC fail-closed (admin-only por padrão) -- nenhuma
#   tela existente muda de comportamento.

# 4.1.0 (2026-08-31): senha provisória padronizada em Sentinel@123 (pedido
# do Julio) -- constante SENHA_PADRAO única em modules/admin_panel.py,
# usada tanto no formulário de criar usuário (já vem pré-preenchida, pode
# trocar na hora) quanto no reset, que virou um BOTÃO ÚNICO ("Resetar para
# a senha padrão") em vez do formulário com campo de texto de antes --
# não precisa mais digitar nada, um clique já reseta pra Sentinel@123.
# Registrado explicitamente (não existe hoje): NÃO há obrigatoriedade de
# troca de senha no primeiro acesso -- sem SMTP confiável pra reset
# autoatendido (auth/recuperar_senha.py), quem não trocar manualmente
# fica com a senha padrão indefinidamente. Candidato de próxima
# funcionalidade se o Julio quiser (campo 'deve_trocar_senha' + tela de
# troca obrigatória interceptando o pós-login).
# Testado em runtime: clicar no botão de reset chama _resetar_senha com
# nova_senha=='Sentinel@123' pro usuário certo (sem exceção, sem mais
# precisar de texto digitado). MINOR -- simplifica um fluxo existente,
# não quebra nada, nenhuma tela nova nem mudança de schema.

# 4.1.1 (2026-08-31): corrige o Modo TV dando "nenhum dado encontrado
# para Jundiaí" mesmo com dado real na base. Causa raiz real: centro_trab
# chega do parser no formato hierárquico completo (ex.: "V.SP.CIJN" —
# core/parser.py::detectar_gerencia_nota já extrai a sigla via
# centro.split(".")[-1]), não a sigla pura "CIJN" — o filtro do Modo TV
# comparava direto com "CIJN" e nunca batia. Corrigido extraindo o último
# segmento (mesma lógica defensiva do parser, cobre tanto formato com
# prefixo quanto sem, e ignora maiúsc./minúsc.). Bônus: quando o filtro
# ainda assim não encontra nada, a tela agora lista os centro_trab reais
# presentes nos dados de SP — identifica na hora se o código fixo mudou,
# sem precisar investigar direto no banco de novo.
#   Achado relacionado, NÃO corrigido aqui (fora do pedido, escopo maior
# — afeta a tela principal, não só o Modo TV): components/filtros.py::
# _opcoes_centros() tem o MESMO problema de fundo — compara as siglas
# puras de CENTROS_POR_GERENCIA (ex. "CIJN") contra os valores brutos
# reais de centro_trab (ex. "V.SP.CIJN"), então a lista "conhecidos"
# nunca bate e todo centro cai como "extra", aparecendo no multiselect
# com o código bruto em vez do nome organizado — sem quebrar o filtro em
# si (a seleção/comparação funciona, só a apresentação fica feia/sem
# priorização). Registrado pra decisão do Julio antes de mexer.
# Testado em runtime: dataset com centro_trab "V.SP.CIJN" e variante
# minúscula "v.sp.cijn" agora é encontrado corretamente (2 notas, exclui
# a de outro centro); cenário sem nenhuma nota de Jundiaí mostra o aviso
# E a lista de centro_trab realmente disponíveis; guard de permissão e
# giro de slides re-confirmados intactos. PATCH -- bugfix, mesmo
# comportamento esperado.

# 4.2.0 (2026-08-31): Modo TV ganha tela de seleção de Gerência +
# Coordenação (pedido do Julio) em vez de Jundiaí fixo no código. Só
# aparece na primeira vez (sidebar normal, widgets visíveis); depois de
# "▶️ Iniciar" fica salva em session_state pro resto da sessão e entra no
# loop de sempre. Gerências disponíveis: só SP e VP — são as únicas com
# CENTROS_POR_GERENCIA (sigla de centro_trab) preenchido em
# core/glossarios.py; as 4 gerências novas (FN/FS/RJ/LC) têm nome de
# coordenação cadastrado mas ainda sem a sigla correspondente (mesma
# limitação de dado já registrada no projeto) — generalizar é só
# preencher esse mapeamento quando o dado existir.
#   Resposta à pergunta do Julio sobre a sessão cair pra tela de login
# sozinha: confirmado em auth/login.py que NÃO existe token/JWT
# persistido nem timeout por tempo — a sessão só cai se o processo do
# Streamlit reiniciar (novo deploy/push, restart do servidor, crash), já
# que o login vive só em st.session_state sem cookie. Documentado
# explicitamente no topo do módulo.
# Testado em runtime: tela de seleção mostra Gerências=[SP,VP] e
# Coordenações reais de SP=[Jundiaí,Paranapiacaba,Piaçaguera]; fluxo
# real de clique (selecionar "Jundiaí" no dropdown + clicar "Iniciar")
# salva tv_gerencia=SP/tv_centro_trab=CIJN/tv_nome_local=Jundiaí
# corretamente em session_state; guard de permissão, filtro de
# centro_trab, giro de slides e diagnóstico de "sem dado" re-confirmados
# intactos depois da escolha. MINOR -- funcionalidade nova compatível,
# rota/permissão/comportamento do loop em si não mudam.

# 4.2.1 (2026-08-31): corrige de vez o "sem dado" do Modo TV (a correção
# do 4.1.1 tinha ficado incompleta) + botão de sair. Diagnóstico real
# trazido pelo Julio: os centro_trab realmente presentes em SP são
# "E.SP.IPA, E.SP.IPG, V.SP.IPA, V.SP.IPG, V.SP.PJU" — nenhum contém
# "CIJN". Causa raiz de verdade: centro_trab NÃO termina na sigla da
# coordenação — termina no PÁTIO (core/glossarios.py::PATIOS_POR_CENTRO:
# CIJN → [IJN, ILA, IAB]). "V.SP.IPA" é o pátio IPA, que pertence à
# coordenação CIPA (Piaçaguera), não a CIJN. O filtro do 4.1.1 comparava
# o último segmento contra a sigla da coordenação inteira — nunca ia
# bater, porque essa sigla nunca aparece sozinha no dado.
#   Corrigido comparando contra a LISTA de pátios da coordenação
# (PATIOS_POR_CENTRO[sigla]), não mais uma sigla única — COORDENACOES_TV
# agora é {gerência: {nome: [pátios]}}, encadeando
# COORDENACOES_POR_GERENCIA → CENTROS_POR_GERENCIA → PATIOS_POR_CENTRO.
# tv_centro_trab virou tv_patios (lista) em session_state.
#   Achado dos dados reais nesse mesmo diagnóstico (não é mais bug de
# código): os dados de SP carregados até agora só têm pátios de
# Piaçaguera (IPA) e Paranapiacaba (IPG) + um "PJU" não catalogado em
# PATIOS_POR_CENTRO — nenhum pátio de Jundiaí (IJN/ILA/IAB) ainda. É
# upload pendente pra essa coordenação, não um bug de filtro.
#   Botão "🚪 Sair do Modo TV" (pedido do Julio): fica visível o tempo
# todo durante o loop (removido stButton da lista de seletores CSS
# escondidos — nenhum st.button "solto" aparecia nos slides mesmo, só
# st.download_button, que continua escondido por seu próprio testid).
# Limpa as chaves de sessão do Modo TV e navega de volta pra
# gerencia_<sigla> — sai de vez, não só reseta a escolha.
# Testado em runtime: filtro com pátios reais (V.SP.IJN maiúsculo +
# v.sp.ila minúsculo) encontra as 2 notas de Jundiaí, exclui a de IPA;
# cenário sem nenhum pátio de Jundiaí mostra o aviso com a lista de
# pátios esperados + diagnóstico dos centro_trab reais; clique no botão
# de sair confirmado limpando tv_gerencia e navegando pra 'gerencia_sp';
# guard de permissão, seleção e giro de slides re-confirmados intactos.
# PATCH -- bugfix + ajuste de fluxo, mesma API/rota.

# 5.0.0 (2026-09-01): três pedidos do Julio no mesmo lote.
#   (1) "Alertas Automáticos" e "Visão de Campo" (modules/alertas.py,
# modules/visao_campo.py) viram admin-only — "não faz sentido da maneira
# que está" pros outros perfis. Bloqueio real via require_admin() (novo
# guard usado, já existia em auth/permissions.py sem nenhum caller até
# agora) no topo das duas telas, não só o botão sumindo da sidebar
# (modules/home.py::_render_nav_buttons) — acesso direto por
# session_state["pagina"] antigo também cai no guard.
#   (2) Score sai do sidebar de cada Gerência (SP/VP/Geral tinham cada
# uma o SEU expander "⚙️ Score", nenhum deles salvava nada — resetava pro
# padrão a cada F5/sessão) e vira UM painel só em Administração →
# Configurações → "🎯 Score — Pesos e Multiplicadores", persistido de
# verdade (tabela configuracoes, gerencia=NULL — config global pra SP, VP,
# Geral e Modo TV; decisão registrada no cabeçalho de core/score_engine.py
# por não ter sido confirmada explicitamente antes de codar: os 3
# expanders antigos já usavam os mesmos valores padrão, então não perde
# nada de fato hoje). Peso de Prioridade migrou junto, como pedido. Toda
# dimensão multiplicadora passa a seguir o mesmo padrão "selecionável +
# peso por item" (pedido explícito): Família de defeito (VP e EE
# continuam com listas separadas — vocabulário diferente, não é
# por-Gerência) e Tipo (CT/PV) ganharam esse tratamento; Tipo de Inspeção
# é DIMENSÃO NOVA no score (Ronda/Drone/Trackstar/etc., mesmo catálogo
# dinâmico do filtro homônimo) — nasce OFF e sem peso salvo, então ninguém
# tem o próprio score recalculado sozinho no dia do deploy. render_score_
# sidebar() foi removido de vez (core/score_engine.py); carregar_score_
# config() (cacheada, ttl=300, invalidada na hora do save) é a nova fonte
# única, chamada por gerencia_dashboard.py, gerencia_geral.py e também
# modo_tv.py (Modo TV usava ScoreConfig() puro/hardcoded antes — passa a
# refletir os mesmos pesos configurados). _get_config/_salvar_config
# também saíram de dentro de modules/admin_panel.py e viraram fonte única
# em database/queries.py (get_config/salvar_config), pra score_engine.py
# poder ler sem import circular. Upload/parser (core/parser.py) e
# snapshots (core/snapshots.py) NÃO foram alterados de propósito — o
# score ali continua com pesos de fábrica fixos (congelado, pra manter
# histórico comparável mesmo se o admin mudar pesos depois).
#   (3) Bugfix: st.date_input de "Abertura da Nota"/"Encerramento da
# Nota" (components/filtros.py, na sidebar) parecia sempre vazio ao
# clicar — não estava vazio, a REGRA CSS genérica que pinta todo texto da
# sidebar de branco (pensada pros textos sobre o fundo escuro da sidebar,
# modules/home.py) também pintava de branco o valor dentro do campo de
# data, que o BaseWeb renderiza sobre fundo claro — texto branco em caixa
# branca, invisível. Corrigido com uma regra mais específica (cor preta,
# sem mexer no fundo, que já era o padrão claro do próprio BaseWeb) que
# vence a genérica na cascata.
# Testado em runtime (AppTest): guard bloqueia usuario/assistente nas 2
# telas sem exceção e com mensagem clara, admin continua vendo os 2
# botões na sidebar e usuário comum não vê nenhum dos dois; carregar_
# score_config() cai nos padrões de código quando não há nada salvo ainda
# (idênticos aos que os 3 expanders antigos usavam); aba Configurações
# renderiza o novo painel sem exceção; clique em "Salvar Configuração de
# Score" grava as 12 chaves esperadas em configuracoes.
# MAJOR -- reorganização de fluxo (Score sai do sidebar, vira config
# persistida) + restrição de acesso a 2 telas inteiras.

# 5.1.0 (2026-09-01): Julio pediu de volta, ainda no mesmo dia, o que o
# 5.0.0 tinha simplificado pra config única: "pode haver mais de uma
# configuração distinta para cada Gerência Local". core/score_engine.py::
# carregar_score_config() ganhou o parâmetro `gerencia` obrigatório — cada
# Gerência (SP/VP/FN/FS/RJ/LC) e a Geral/Modo TV voltam a ter sua PRÓPRIA
# linha em `configuracoes` (coluna gerencia = a sigla), como já era antes
# do 5.0.0, só que agora salvo de verdade (motivo do 5.0.0 original).
# Todos os 3 callers (gerencia_dashboard.py, gerencia_geral.py, modo_tv.py)
# passam a sigla certa. O painel em Administração ganhou um seletor
# "🏭 Configurando a Gerência" (SP/VP/FN/FS/RJ/LC/GERAL) — toda a edição
# abaixo dele é daquela Gerência; troquei os keys dos widgets pra incluir
# a Gerência no prefixo (cfg_score_{GER}_...), senão editar SP e trocar
# pra VP mostraria o valor ainda não salvo de SP (widget com key fixa
# ignora o value= depois da 1ª renderização).
#   Dois pedidos extras no mesmo lote: (1) "📸 foto" de como a Gerência
# selecionada está calculando o score AGORA, mostrada ANTES dos controles
# de edição — core/score_engine.py::render_conteudo_transparencia() é o
# conteúdo de render_painel_transparencia() extraído sem o st.expander
# embutido (Streamlit não permite expander dentro de expander, e o
# painel de Score já é um expander); (2) botão "♻️ Resetar para o padrão"
# por Gerência — grava de volta os *_PADRAO de código e limpa os
# session_state daquela Gerência (senão os widgets, por terem key fixa,
# continuariam mostrando o valor antigo mesmo com o banco já resetado).
#   Achado ao testar o reset: number_input com min/max fixo (0–5) quebra a
# aba INTEIRA se o valor salvo estiver fora da faixa (ex.: editado à mão
# no Supabase) — StreamlitValueAboveMaxError, e aí o admin nem consegue
# abrir a tela pra corrigir. Corrigido com _clamp() (novo helper em
# admin_panel.py) em todo `value=` que lê peso salvo — só afeta a exibição,
# o cálculo real em core/score_engine.py não impõe faixa nenhuma.
# Testado em runtime (AppTest): config salva só pra SP não vaza pra VP
# (isolamento real); painel renderiza com o seletor certo (7 opções,
# default SP); clique em Salvar grava as 12 chaves com gerencia='SP';
# clique em Resetar (com SP pré-sujo, inclusive com um peso fora da faixa
# 0–5) grava os padrões de fábrica e o widget na tela já reflete isso,
# sem quebrar.
# MINOR -- capacidade nova (seletor por Gerência, foto do estado atual,
# reset ao padrão) sobre a mesma tela introduzida no 5.0.0 no mesmo dia.

# 5.1.1 (2026-09-01): o fix de CSS do 5.0.0 pro st.date_input (Abertura/
# Encerramento da Nota) não resolveu — Julio confirmou com print, campo
# continuava em branco. A tentativa anterior só forçava `color` no
# `<input>`; o texto visível do BaseWeb provavelmente está num <div>/<span>
# interno, não direto no input (mesma armadilha já registrada com BaseWeb
# no app irmão Gestão_OS: precisa pintar TODOS os descendentes, não
# elemento por elemento). modules/home.py::_inject_sidebar_css() reforçado:
# `*` dentro de [data-testid="stDateInput"] pinta tudo de preto, com
# exceção explícita do <label> ("Início"/"Fim"), que volta a branco (regra
# mais específica que a wildcard, continua legível sobre o fundo escuro da
# sidebar); fundo do <input> passa a #ffffff forçado (antes ficava
# "transparent", dependendo do padrão do próprio BaseWeb — mais frágil).
# Não pôde ser validado visualmente neste sandbox (sem navegador real) —
# só sintaxe/CSS revisados; aguardando confirmação do Julio em produção.
# PATCH -- bugfix (correção de um fix que não pegou).

# 6.0.0 (2026-09-02): dois achados reais do Julio testando com um usuário
# de teste, ambos de segurança/escopo de dado.
#
#   (1) RBAC de Gerência estava furado pro perfil "usuario": criou uma
# conta usuário com Gerência SP delegada e ela enxergava TODAS as outras
# Gerências (botão habilitado na sidebar pra cada uma) e também a Visão
# Geral (SP+VP combinadas) — mais que o escopo dela. Causa raiz:
# auth/permissions.py::can_see_gerencia() tinha uma regra explícita
# "Usuário: pode ver tudo (somente leitura)", só "Assistente" era restrito
# à própria Gerência. Corrigido: a regra agora é sobre TER ou NÃO uma
# Gerência delegada (campo `gerencia` do cadastro), não sobre o nome do
# perfil — com Gerência delegada (usuario OU assistente), só ela, nem
# Visão Geral; sem Gerência delegada (gerencia=NULL, hoje só acontece com
# Admin/contas globais), vê tudo. Nova can_ver_visao_geral() com a mesma
# regra. E — mais importante — o bloqueio deixou de ser só o botão sumir
# da sidebar: require_gerencia(sigla)/require_visao_geral() (novos guards
# em auth/permissions.py) entram no TOPO de render_gerencia() (dashboard
# genérico), render_gerencia_placeholder() (Gerências ainda sem dashboard)
# e render_gerencia_geral() — um session_state velho/manipulado não
# contorna mais o bloqueio, mesmo padrão de defesa já usado pra
# Alertas/Visão de Campo (require_admin, 2026-09-01).
#
#   (2) Criou um usuário de teste e não foi pedido pra trocar a senha
# provisória — toda conta nova (e todo reset de senha) nasce/volta pra
# SENHA_PADRAO ("Sentinel@123", igual pra todo mundo) e não havia
# NENHUMA obrigatoriedade de troca (limitação já documentada antes — sem
# SMTP confiável pra reset autoatendido, a rede corporativa bloqueia porta
# de saída SMTP). Novo campo usuarios.deve_trocar_senha (ver
# database/schema_deve_trocar_senha.sql — rodar no Supabase) setado TRUE
# em toda criação (_criar_usuario) e todo reset (_resetar_senha) de
# usuário em modules/admin_panel.py. Nova tela
# auth/trocar_senha_obrigatoria.py intercepta o app INTEIRO em
# app.py::main() (antes de sidebar/rotas) enquanto esse campo for TRUE —
# só sai trocando a senha (API admin do Supabase, mesmo mecanismo sem
# SMTP já usado em auth/recuperar_senha.py e no reset do admin) ou fazendo
# logout. Aba Usuários do Painel Admin ganhou coluna "Senha Provisória"
# (🔑 Pendente / ✅ Trocada) pro admin ver quem ainda não trocou.
#
# Testado em runtime (AppTest): usuário com Gerência SP delegada bloqueado
# ao tentar ver VP e a Visão Geral (mensagem clara, sem exceção), mas
# acessa a própria SP normalmente; assistente com Gerência VP continua
# bloqueado tentando ver SP (regra que já existia, confirmado que não
# regrediu); admin acessa qualquer Gerência sem bloqueio; um perfil
# usuario SEM Gerência delegada (gerencia=NULL) continua vendo tudo
# (fallback intencional); sidebar do usuário SP só mostra o botão da
# própria SP (sem as outras 5 Gerências nem Visão Geral). Troca de senha:
# rejeita senha <8 caracteres e senhas que não conferem sem chamar a API;
# troca bem-sucedida chama update_user_by_id com o auth_user_id certo e
# desmarca deve_trocar_senha; conta sem auth_user_id salvo usa o fallback
# por e-mail (mesmo mecanismo do reset de senha); botão cancelar faz
# logout.
# MAJOR -- duas correções de segurança/escopo de dado no mesmo lote.

# 6.0.1 (2026-09-02): confirmado pelo Julio que o fix de CSS do 5.1.1
# funcionou (data aparece preenchida) — mas os rótulos "Início"/"Fim" de
# Abertura/Encerramento da Nota ficavam acinzentados, não no branco
# "cheio" dos demais títulos da sidebar. Causa: o wrapper de rótulo do
# Streamlit (stWidgetLabel) carrega um `opacity` próprio (texto secundário,
# pensado pra tema claro) — `color:#fff` sozinho não resolve opacity.
# modules/home.py::_inject_sidebar_css() ganha `opacity:1 !important`
# junto do color, no <label> e no wrapper stWidgetLabel dentro de
# stDateInput. Só os rótulos — os campos de data em si (já corrigidos no
# 5.1.1) não foram tocados, como pedido.
# PATCH -- ajuste de estilo, sem mudar comportamento.

# 6.0.2 (2026-09-02): o fix do 6.0.1 piorou em vez de resolver — Julio
# reportou "Início"/"Fim" agora em PRETO (antes era cinza esmaecido). Causa
# raiz de verdade: o texto "Início"/"Fim" fica num <p> AINDA MAIS interno
# (dentro de stMarkdownContainer), não direto no <label>/stWidgetLabel que
# o 6.0.1 pintou de branco. Esse <p> é um dos "TODOS os descendentes" que
# a regra `* {color:preto}` do 5.1.1 (pensada pro VALOR da data) também
# pinta — e uma regra que bate DIRETO num elemento sempre vence a cor
# herdada do pai, não importa a especificidade do pai (por isso pintar só
# o <label> de branco não tinha efeito nenhum no <p> de dentro). Corrigido
# em modules/home.py::_inject_sidebar_css() acrescentando `label *` e
# `[stWidgetLabel] *` às regras brancas — cobre TODOS os descendentes do
# rótulo, com especificidade maior que a wildcard genérica, então essa
# parte específica vence e o resto do campo (o valor da data) continua
# preto normalmente.
# PATCH -- ajuste de estilo, sem mudar comportamento (correção do 6.0.1).

# 6.1.0 (2026-09-02): Modo TV — 3ª e última correção do filtro (pendência
# registrada desde 2026-09-01: "ainda não apareceu nada... Voce deverá
# filtrar o centro de Trabalho apenas. Deixar a Opção para filtrar os
# Trechos"). Histórico completo no cabeçalho de modules/modo_tv.py: 1ª
# tentativa comparava contra a sigla da coordenação (nunca batia), 2ª
# contra a lista de pátios da coordenação (corrigia a comparação, mas
# ainda dependia de COORDENACOES_POR_GERENCIA/CENTROS_POR_GERENCIA
# estarem preenchidos e alinhados — só SP/VP tinham, e mesmo assim o
# Julio reportou "ainda não apareceu nada"). Abandona "Coordenação"
# inteiramente: a tela de seleção agora pergunta Gerência + Centro de
# Trabalho (multiselect com os valores REAIS já presentes nos dados,
# mesma fonte de components/filtros.py) + Trecho opcional, e o filtro em
# si é uma comparação DIRETA (.isin()) contra o valor bruto de
# centro_trab — sem nenhum split/parsing de hierarquia, exatamente o
# mesmo mecanismo já usado e comprovado no filtro "🏢 Centro de Trabalho"
# de toda tela de Gerência. Funciona pra QUALQUER gerência com dado
# carregado (LISTA_GERENCIAS inteira), não só SP/VP — não depende mais
# de nenhum glossário de coordenação/pátio estar preenchido.
# session_state: tv_patios/tv_centro_sigla saem, entram tv_centros
# (lista de Centro de Trabalho) e tv_trechos (lista opcional de Trecho).
# Testado em runtime (AppTest): tela de seleção lista os Centros de
# Trabalho REAIS presentes nos dados (não mais nomes de coordenação);
# fluxo real (selectbox de Gerência + multiselect de Centro + clique em
# Iniciar, sem atalho por session_state) grava a escolha certa;
# comparação direta contra centro_trab bruto (formato "V.SP.IJN") acha as
# notas certas e exclui as de outro centro; Trecho filtra em cima do
# Centro já escolhido; aviso de "sem dado" continua listando os Centros
# reais disponíveis pra diagnóstico; botão sair continua limpando a
# sessão do Modo TV.
# MINOR -- corrige o fluxo de filtro que estava impedindo o recurso de
# funcionar de fato; não muda schema/tela nova, é o mesmo recurso do
# 4.2.0/4.2.1/5.0.0 finalmente funcionando como pedido.

# 7.0.0 (2026-09-05): novo recurso "Diagnosticada" — visão híbrida VP/EE/
# RASF ganha uma 4ª fonte de upload: "Tratamento de Notas" (planilha do
# Técnico Fiscal, coluna "Status diag ok": Diagnosticada/Diagnosticar).
# Pedido do Julio, motivado por achado real dele: reparou que a série
# histórica do Tratamento é bem mais curta que a de Notas, e que muitas
# notas "Aberta" não constam no Tratamento.
#
# Análise (comparando "Notas em Aberto GG.xlsx" x "Tratamento de Notas
# GG.xlsx", 146.426 x 11.228 linhas): das 30.067 notas VP com
# status_amigavel='Aberta', 19.230 (64%) não têm registro no Tratamento.
# Mas ao cruzar com status_final (Julio: "verifique se em algum outro
# campo ela está como concluída, NAPL, NRAV etc."), 15.544 dessas (80,8%)
# JÁ mostram status_final='Encerrado' — não é falta de diagnóstico, é
# status_usuario que ficou preso em "ABER" sem acompanhar o encerramento
# real (confirmado por status_sistema='MSEN', código técnico de nota
# encerrada). Só as 3.686 restantes (concentradas em RJ, 53%) são
# genuinamente abertas em todo campo.
#
# Daí a classificação de 5 categorias (core/diagnostico.py):
#   Sim / Não (no Tratamento como Diagnosticada/Diagnosticar)
#   Pendente Saneamento             (Aberta, ausente, status_final Aberto — precisa diagnóstico de verdade)
#   Encerrada — Aguarda Baixa no SAP (Aberta, ausente, status_final Encerrado — só falta regularizar o status)
#   Não se Aplica                   (não-Aberta ausente do Tratamento — comportamento normal)
#
# O que foi construído:
#   - database/schema_notas_tratamento.sql — tabela notas_tratamento +
#     amplia CHECK de uploads_historico.disciplina pra incluir 'TRATAMENTO'.
#   - core/parser.py::processar_planilha_tratamento() — pipeline enxuto
#     (reaproveita Formato D + detecção de gerência por linha, já
#     confirmada 100% na planilha real; sem score/família, não se aplica
#     a essa fonte).
#   - core/diagnostico.py (novo) — calcular_diagnosticada() (cruza por
#     numero_nota) + render_resumo_diagnosticada() (gráfico/KPIs) + texto
#     de ajuda das 5 categorias.
#   - modules/data_uploader.py — nova disciplina "TRATAMENTO" no upload,
#     mesmo padrão anti-duplicação (arquiva base anterior, 1 upload ativo
#     por gerência) e mesmo suporte a arquivo com várias Gerências juntas.
#   - database/queries.py — get_tratamento_gerencia/get_tratamento_cached.
#   - components/filtros.py — filtro "🔍 Diagnosticada" (multiselect) com
#     help= explicando as 5 categorias (pedido do Julio: "coloque um ? do
#     lado do filtro explicando o que é cada categoria").
#   - modules/gerencia_dashboard.py — coluna calculada ao vivo (mesmo
#     padrão do score, nunca gravada em `notas`), só nas linhas VP (EE
#     sempre "Não se Aplica" — não tem esse fluxo).
#
# Testado em runtime: dry-run do parser real contra as 2 planilhas
# verdadeiras (sem gravar no Supabase) — Formato D detectado, disciplina
# VP auto-detectada, 100% de gerência auto-detectada em ambas; a
# classificação final do pipeline bate CONTRA o cálculo manual, linha por
# linha, nas 4 categorias (3.686 / 15.544 / 9.721 / 1.116, exatas);
# AppTest cobre os 5 casos de calcular_diagnosticada isoladamente, o
# filtro aparecendo com as 5 opções certas, o painel resumo renderizando,
# e o caso de Gerência ainda sem nenhum upload de Tratamento (defensivo,
# sem exceção).
#
# Pendências: só cobre as telas de Gerência (gerencia_dashboard.py) por
# ora — Visão Geral e Modo TV ainda não recebem a coluna/filtro
# (fast-follow, se o Julio confirmar que quer lá também).
# MAJOR -- tela/fluxo novo (upload de Tratamento) + tabela nova no schema.

# 7.0.1 (2026-09-06): performance — Julio reportou o app "pesado"/"não
# fluida", lento desde a tela de login. Achado real:
# core/score_engine.py::carregar_score_config() fazia **12 chamadas
# SEQUENCIAIS** de get_config() (uma por peso do Score) toda vez que o
# cache de 5min expirava — em cada Gerência aberta (SP/VP/GERAL/Modo TV,
# cada um com seu próprio cache). Na rede corporativa da MRS, que tem
# proxy no meio (latência por requisição já documentada neste projeto),
# 12 round-trips sequenciais por Gerência é um custo real, não teórico —
# some ao tempo de _carregar_dados() (2 chamadas) + get_tratamento_cached
# (1, novo no 7.0.0) + sidebar (2), então "entrar e ver a primeira
# Gerência" chegava a ~17 round-trips ao banco antes de renderizar algo.
#
# Corrigido: nova database/queries.py::get_configs_gerencia(gerencia,
# chaves) busca VÁRIAS chaves de `configuracoes` numa ÚNICA query
# (`.in_("chave", [...])`), em vez de uma por chave. carregar_score_
# config() passa a fazer 1 round-trip em vez de 12 — reduz o total de
# ~17 pra ~6 round-trips numa primeira abertura de Gerência com cache
# frio. Comportamento e valores idênticos (mesmo fallback por chave
# ausente, mesmo cache de 5min) — só menos chamadas de rede.
#
# Testado: contagem de chamadas confirmada via fake (0 chamadas a
# get_config, exatamente 1 a get_configs_gerencia, onde antes eram 12);
# suíte de testes do painel de Score (isolamento por Gerência, seletor,
# Salvar, Resetar) revalidada sem regressão.
#
# Não descarta outras causas fora do meu alcance de visão (cold-start do
# Streamlit Community Cloud após inatividade, tier de recursos do
# container) — se continuar lento após o deploy desta versão, vale
# checar o painel "Manage app" do Streamlit Cloud.
# PATCH -- otimização, sem mudar comportamento/valores.

# 8.0.0 (2026-09-06): segurança — achado de revisão automática em
# auth/recuperar_senha.py::solicitar_reset_senha(): a senha temporária
# gerada e enviada por e-mail em texto puro não forçava troca no próximo
# login (diferente do reset manual do admin e da criação de usuário, que
# já forçavam via `deve_trocar_senha` desde o 6.0.0). Corrigido: chama
# atualizar_deve_trocar_senha(usuario['id'], True) logo após trocar a
# senha no Supabase Auth — reduz a janela de exposição da senha que
# acabou de circular por e-mail. Mesmo padrão já usado em
# modules/admin_panel.py::_resetar_senha() e _criar_usuario().
# MAJOR -- correção de segurança (regra do próprio changelog: correção
# de segurança conta como MAJOR mesmo sem tela nova/mudar fluxo visível).

# 9.0.0 (2026-09-06): duas Gerências novas — "GC" e "AU" — achadas
# analisando RASF GG.xlsx (base histórica densa, 23.012 linhas) antes do
# Julio subir de vez. 30,7% das notas de EE vinham com "Gerência" = algo
# que não batia em nenhuma sigla conhecida; investigando os PÁTIOS reais
# por trás de cada código (não só a sigla — os pátios se espalham por
# várias regiões diferentes, inclusive pátios que já são de SP, ex.
# "IPG"), ficou claro que "GC" (4.102 notas) e "AU" (143 notas) não são
# coordenações regionais — são equipes CENTRAIS de EE. Confirmado pelo
# Julio: "AU" = automação (sistemas embarcados autônomos, abrem falha
# pra registro/análise — comportamento esperado, não erro de dado);
# "GC" ainda sem nome confirmado (nome_gerencia usa placeholder
# explícito, ver core/glossarios.py). Julio escolheu tratá-las como
# Gerências próprias (opção 1, das 3 levantadas: 7ª/8ª Gerência × repartir
# nota a nota por pátio × deixar de fora) — mais simples, e a estrutura
# genérica de Gerência (modules/gerencia_dashboard.py) já foi desenhada
# pra isso: bastou adicionar "GC"/"AU" a core/glossarios.py::
# LISTA_GERENCIAS (+ NOME_GERENCIA/NOME_CURTO_GERENCIA/COR_GERENCIA;
# COORDENACOES_POR_GERENCIA fica vazio de propósito pras duas, não são
# coordenações regionais) — dashboard, filtro de Score, Modo TV, sidebar,
# tudo herda automaticamente por já usar LISTA_GERENCIAS dinamicamente em
# vez de listar as 6 siglas na mão (varrido o projeto inteiro pra
# confirmar: só os snapshots legados de outra versão tinham a lista
# hardcoded, nenhum arquivo vivo).
#
# Pendência registrada, não resolvida ainda: "FA" (Ferrovia do Aço,
# confirmado pelo Julio = FN+FS juntas) segue sem solução — ao contrário
# de GC/AU, "FA" tem 4 códigos de Centro de Trabalho com volume real
# (FJC, FDE, FPT, FOJ — juntos, dezenas de milhares de notas em 3 bases
# diferentes) que precisam ser repartidos entre FN e FS, e isso exige
# saber qual código é de qual Gerência — informação que só o Julio tem.
# Aguardando resposta antes de mexer em core/glossarios.py::
# COORDENACAO_REALOCADA (mesmo mecanismo já usado pro caso do Barão de
# Juparanã, só falta a resposta de qual código vai pra qual lado).
#
# Testado: dry-run do parser real (core/parser_rasf.py) contra o arquivo
# verdadeiro confirma "GEE.GC"→"GC" (4.102) e "GEG.AU"→"AU" (143)
# resolvendo corretamente (antes: None/NaN pros dois); suítes de teste de
# RBAC (7 casos) e do painel de Score (5 casos, com a lista de Gerências
# atualizada de 6 pra 8 opções) revalidadas sem regressão.
# MAJOR -- 2 Gerências novas (tela/fluxo novo, mesmo nascendo da estrutura
# genérica já existente) + correção de integridade de dado (4.245 notas
# de EE que estavam sendo descartadas silenciosamente do upload).

# 10.0.0 (2026-09-06): "FA" (Ferrovia do Aço) resolvido — pendência
# registrada no 9.0.0. Julio confirmou a Gerência dona de cada um dos 4
# códigos de Centro de Trabalho que apareciam sob "FA":
#   FJC = P1-07 / São Brás do Suaçuí   -> FN (Frente Norte)
#   FDE = São João del Rei / P1-13     -> FS (Frente Sul)
#   FOJ = Bom Jardim / P2-06           -> FS (Frente Sul)
#   FPT = Quatis / P2-13               -> FS (Frente Sul)
# (Julio escreveu "FDS" na resposta — tratado como o mesmo código "FDE"
# que de fato aparece nos dados reais das 3 planilhas, único dos 4 que
# não bateu literalmente; registrado no comentário do código pra
# verificação futura caso não seja o mesmo código.)
# Adicionado a core/glossarios.py::COORDENACAO_REALOCADA (mesmo mecanismo
# já usado pro Barão de Juparanã) — vale pros dois parsers (core/parser.py
# e core/parser_rasf.py) de uma vez, já que os dois leem do mesmo dict.
# "ZAS" (5º código sob "FA", menor volume) já tinha sido resolvido sozinho
# no 9.0.0 (já cadastrado como coordenação de FN).
#
# Testado: dry-run do parser real (core/parser_rasf.py) contra RASF
# GG.xlsx confirma FN=982 e FS=1.790 notas antes classificadas como
# gerência=None — resta só 38 linhas (de 23.012) genuinamente
# irrecuperáveis (códigos truncados/vazios no export, ex. "GEGMI-"),
# irrelevante pra qualquer análise; suíte de RBAC (7 casos) revalidada
# sem regressão.
# MAJOR -- correção de integridade de dado (mais ~2.772 notas de EE, nas
# 3 bases, que estavam sem Gerência classificada corretamente).

# 10.0.1 (2026-09-07): remove "RASF — Base Congelada 2025 (YoY)" do
# seletor de Disciplina no Upload (modules/data_uploader.py). Pedido do
# Julio: "pode tirar... pois não existe" — achado anterior (mesma
# análise das planilhas) já tinha revelado que aquela "base congelada"
# nunca foi uma base histórica separada de verdade, era um acompanhamento
# de meta; a base histórica real é a mesma do RASF vivo, só mais densa
# (RASF GG.xlsx, já integrado no 9.0.0/10.0.0). Função
# (_render_upload_baseline), parser (core/parser_rasf_baseline.py) e
# tabela (rasf_baseline) ficam intactos — só inacessíveis pelo Upload
# agora; a aba Gestão de Dados do Painel Admin continua listando
# "RASF_BASE" (é ferramenta de limpeza/gestão, não de criação — mantém
# caso algo já tenha sido gravado lá antes).
# PATCH -- remove opção de menu que nunca teve uso real, sem mudar
# comportamento de nada que já funciona.

# 11.0.0 (2026-09-11): telefone de recuperação de senha — pedido do Julio
# na véspera de liberar o Sentinel pra mais gente (relato de e-mail de reset
# não chegando; SMS vira canal prioritário, ainda a implementar — esta versão
# só CAPTURA e guarda o número).
#   - database/schema_telefone.sql (novo) — usuarios.telefone TEXT, E.164.
#   - auth/telefone.py (novo) — validar_e_formatar_telefone(): função pura,
#     aceita celular BR em grafia comum, normaliza pra +55DDDNNNNNNNNN,
#     rejeita DDD/tamanho inválido.
#   - auth/trocar_senha_obrigatoria.py — ganha o campo "Celular com DDD" no
#     mesmo formulário da troca de senha (pedido explícito: capturar no
#     momento em que a pessoa já está trocando a senha). Nova conta e todo
#     reset passam por aqui — telefone vira obrigatório pra concluir a troca.
#   - auth/confirmar_telefone.py (novo) — prompt único equivalente pra quem
#     já tinha conta ANTES desta versão (deve_trocar_senha já era False, não
#     passa mais pela tela acima). app.py::main() intercepta com esta tela
#     só enquanto usuarios.telefone estiver vazio; depois de preencher, some
#     de vez (mesmo padrão de gate da troca de senha).
#   - database/queries.py::atualizar_telefone() — mesmo padrão best-effort
#     de atualizar_deve_trocar_senha/atualizar_ultimo_login.
#   Fora do escopo desta versão (fast-follow): envio de SMS em si (Brevo API
#   HTTP) e o fluxo de reset por SMS — hoje só coleta o número; reset
#   autoatendido continua por e-mail (auth/recuperar_senha.py).
# Testado: validar_e_formatar_telefone com celular/fixo em grafias variadas
# (com/sem +55, com máscara, DDD inválido, 9º dígito faltando) — só os
# formatos válidos passam; py_compile de todos os arquivos tocados.
# MAJOR -- mudança de schema (usuarios.telefone) + telas novas/fluxo novo
# (regra do próprio changelog).

# 12.0.0 (2026-09-11): reset de senha autoatendido passa a avisar por SMS
# (API HTTP do Brevo) em vez de só e-mail — pedido do Julio, mesmo dia,
# como sequência direta da 11.0.0 (captura de telefone).
#   - integracoes/brevo.py (novo, pacote novo) — enviar_sms(): POST em
#     api.brevo.com/v3/transactionalSMS/sms (chave REST — DIFERENTE da
#     chave SMTP já usada pro e-mail). Falha (config ausente, rede,
#     rejeição do Brevo) -> False, silenciosa.
#   - auth/recuperar_senha.py::solicitar_reset_senha() — ordem de canal
#     agora é SMS primeiro (se tem telefone) -> e-mail (se tem e-mail
#     corporativo real) -> nenhum dos dois = pede pro admin. Corrige de
#     quebra uma limitação real: conta só-matrícula (email_gerado=True)
#     NUNCA conseguia reset autoatendido antes — a checagem antiga
#     (`if usuario.get("email_gerado") or not auth_user_id`) barrava com
#     "sem e-mail" mesmo quando a intenção real era só garantir que dava
#     pra AVISAR a pessoa em algum canal. Agora, com telefone cadastrado
#     (11.0.0), essas contas se recuperam sozinhas por SMS.
#   - Freio novo contra abuso: _cooldown_ativo() bloqueia pedido repetido
#     pra mesma conta consultando logs_acesso (reaproveitado, sem tabela
#     nova) — o cooldown de 60s em session_state já existia mas é só
#     client-side (burlável recarregando a aba, mesmo gap do Fin360
#     docs/10 A1); SMS custa por mensagem, então esse freio server-side
#     passa a valer também aqui.
#   - requirements.txt: `requests` como dependência direta (usada por
#     integracoes/brevo.py). secrets.toml.example ganhou [smtp] (documentado
#     pela 1ª vez, já era lido pelo código) e [brevo] (novo).
# Testado: solicitar_reset_senha com banco/Brevo/Supabase Admin mockados
# (7 cenários — SMS ok, SMS falha->cai pro e-mail, os dois falham, sem
# contato nenhum, conta só-matrícula COM telefone agora funciona via SMS,
# sem auth_user_id, cooldown ativo) — todos corretos; enviar_sms confirmado
# retornando False sem exceção quando [brevo] ainda não está configurado
# (caso real de hoje — falta o Julio adicionar a chave). py_compile de
# todos os arquivos tocados. Não validado em navegador real nem com envio
# de SMS de verdade (sem credencial Brevo neste sandbox).
# MAJOR -- muda o comportamento de um fluxo de segurança (reset de senha) e
# fecha uma lacuna de acesso real (conta só-matrícula sem reset autoatendido).

# 13.0.0 (2026-09-11): reverte o canal SMS do reset de senha (v12.0.0),
# ainda no mesmo dia, ANTES de ir pro ar (o commit da 12.0.0 nunca chegou a
# ser dado push) — decisão do Julio: achava que existia gateway de SMS
# gratuito; não existe (todo provedor sério cobra por mensagem, quem cobra
# de verdade é a operadora na ponta). Sem orçamento pra isso agora, e-mail
# volta a ser o único canal.
#   - auth/recuperar_senha.py::solicitar_reset_senha() volta a ser só
#     e-mail (mesma lógica/mensagens da 10.x) — conta só-matrícula
#     (email_gerado=True) volta a precisar do admin, como sempre foi.
#   - O que FICOU: _cooldown_ativo() (freio server-side contra pedido
#     repetido, reaproveitando logs_acesso) — não tem custo, vale manter
#     mesmo só com e-mail.
#   - integracoes/brevo.py continua no repo, testado, só não é chamado —
#     fica pronto se um dia fizer sentido retomar (provedor mais barato,
#     ou aceitar o custo).
# Testado: 4 cenários mockados (e-mail ok, e-mail falha, só-matrícula sem
# e-mail real não tenta nada, cooldown ativo não reenvia) — todos corretos;
# py_compile.
# MAJOR -- reverte comportamento de um fluxo de segurança (mesmo critério
# usado pra classificar a mudança original).

# 14.0.0 (2026-09-11): reverte a captura de telefone (v11.0.0) — decisão do
# Julio, mesmo lote da 13.0.0: sem SMS ativo, pedir telefone é coletar dado
# pessoal sem finalidade em uso (achado ele mesmo, ao perguntar "então não
# precisa capturar o celular das pessoas, correto?"). Opções apresentadas
# (manter / tornar opcional / remover) — escolheu remover por enquanto.
#   - app.py: tira o gate "confirmar telefone" (elif not telefone) — volta
#     a ser login -> troca de senha obrigatória (se pendente) -> app.
#   - auth/trocar_senha_obrigatoria.py: volta a pedir só a senha nova, sem
#     o campo de celular.
#   - auth/telefone.py, auth/confirmar_telefone.py, integracoes/brevo.py:
#     ficam no repo, DORMENTES (documentado no topo de cada um) — prontos
#     pra reativar se um dia fizer sentido.
#   - database/schema_telefone.sql / usuarios.telefone: a COLUNA NÃO foi
#     removida — evita perder o que já tiver sido capturado no intervalo
#     (v11.0.0 chegou a ir pro ar; v12.0.0/SMS, não). Só fica sem uso.
# Testado: py_compile de app.py e auth/trocar_senha_obrigatoria.py; fluxo
# volta a ser idêntico ao de antes da v11.0.0 (mesma tela, mesmos campos).
# MAJOR -- reverte fluxo de tela (mesmo critério da 13.0.0).

# 14.1.0 (2026-09-11): logo animado mais leve + moldura circular (pedido do
# Julio: "deixar ele leve, sem alterar tamanho/funcionamento" + "borda
# redonda igual o Fin360").
#   - static/Sentinel_logo.mp4: reencodado (ffmpeg, libx264 crf 28, sem
#     áudio — a trilha existia mas o <video> sempre usa `muted`, então era
#     peso morto) — 2,17 MB -> 384 KB (-82%), MESMA resolução (720x720),
#     mesmo loop/autoplay/tamanho de exibição. Frame comparado visualmente
#     (extraído com ffmpeg) antes/depois — sem perda perceptível.
#   - auth/login.py::_render_header() e modules/home.py::_render_logo():
#     vídeo agora dentro de uma div circular (border-radius:50% +
#     overflow:hidden + object-fit:cover), mesma técnica de
#     src/branding.py::render_logo_video do Fin360 — sem o transform:scale
#     de lá (compensa uma margem escura do vídeo deles; o nosso já é limpo
#     e quadrado, não precisa).
# Testado: py_compile; frame do vídeo novo comparado lado a lado com o
# original (visualmente idêntico). Não validado em navegador real — pedir
# confirmação visual do Julio após o deploy.
# MINOR -- melhoria visual/performance aditiva, sem mudar schema/fluxo.

# 14.1.1 (2026-09-14): corrige o botão "🗑️ Limpar filtros" (components/
# filtros.py) não voltando pro estado inicial (relatado pelo Julio: só o
# período ficava filtrado, o resto continuava preenchido, mas nem isso
# funcionava de fato). Causa raiz real: a lista de chaves de session_state
# apagadas pelo botão estava dessincronizada dos widgets atuais do
# formulário -- sobravam `filtro_data_ini_{uid}`/`filtro_data_fim_{uid}`
# (chaves órfãs de antes da separação Abertura/Encerramento) e faltavam as
# chaves reais `filtro_ab_ini_{uid}`/`filtro_ab_fim_{uid}` (Abertura),
# `filtro_enc_ini_{uid}`/`filtro_enc_fim_{uid}` (Encerramento) e
# `filtro_diagnosticada_{uid}`/`filtro_anomalia_{uid}` (multiselects
# adicionados depois, Sessão 2B). Resultado: ao clicar em Limpar, o
# período e esses dois multiselects mantinham a seleção anterior em vez de
# voltar ao padrão (Abertura = ano vigente, Encerramento = intervalo
# completo, demais campos = tudo selecionado).
# Testado: py_compile do arquivo. Não validado em navegador real (sem
# ambiente Streamlit neste sandbox) -- pedir confirmação do Julio após o
# deploy: estreitar um filtro em cada campo (Ramal, Trecho, Diagnosticada,
# Tipo de anomalia, datas de Abertura/Encerramento) e clicar em Limpar
# filtros.
# PATCH -- bugfix, sem mudar comportamento esperado do botão.

# 14.1.2 (2026-09-15): dois ajustes visuais pedidos pelo Julio.
#   (1) assinatura "Desenvolvido por: Julio Paz" centralizada, acima da
#     linha de versão -- no sidebar (modules/home.py::_render_logo(), perto
#     do logo) e na tela de login (auth/login.py::_render_header(), mesmo
#     lugar/estilo, pra manter consistência entre as duas telas).
#   (2) contraste do expander "Esqueci minha senha" na tela de login: o
#     st.caption() de ajuda e o rótulo "Matrícula ou e-mail" usam a cor de
#     texto padrão do Streamlit (cinza-escuro, pensada pra fundo claro) --
#     quase ilegíveis sobre o fundo escuro (#1b2130) da tela de login,
#     como reportado pelo Julio com print. Mesma armadilha de tema
#     escuro/BaseWeb já documentada no sidebar (fix 6.0.2): o texto real
#     mora num descendente interno, pintar só o elemento visado não basta.
#     Corrigido em auth/login.py::_inject_login_css() com wildcard nos
#     testids estáveis do próprio expander (stCaptionContainer,
#     stWidgetLabel), sem tocar no valor digitado no campo nem no texto do
#     botão (já legíveis, seguem como estavam). Expander também ganhou
#     contorno/fundo sutil pra parecer um bloco intencional, não solto no
#     meio da tela.
# Testado: py_compile de auth/login.py e modules/home.py. Não validado em
# navegador real (sem ambiente Streamlit neste sandbox) -- pedir
# confirmação visual do Julio após o deploy.
# PATCH -- ajuste visual pontual, sem mudar comportamento/fluxo.

# 15.0.0 (2026-09-16): upload de Notas (VP/EE) passa a substituir por
# PERÍODO, não a base inteira — pedido do Julio, com exemplo: base
# completa desde 2008, sobe um arquivo só de 2026 → antes isso apagava
# (arquivava) TODO o histórico anterior da Gerência+Disciplina, porque a
# trava de duplicidade era "1 upload ativo por Gerência+Disciplina"
# (uploads_historico.status). Agora só as notas cujo data_nota (abertura)
# cai dentro do período do arquivo novo são substituídas — o resto do
# histórico fica intocado.
#
# Decisões confirmadas com o Julio antes de codar: (1) nota que existia,
# cai dentro do período novo, mas não vem no arquivo novo é arquivada
# junto — o arquivo é a verdade completa daquele período; (2) o período é
# detectado automaticamente (min/max de data_nota do arquivo), com preview
# mostrando quantas notas seriam substituídas vs. preservadas ANTES de
# confirmar; (3) escopo só Notas VP/EE por enquanto — RASF, RASF_BASE (já
# fora de uso) e Tratamento de Notas continuam substituindo a base inteira
# por upload, sem nenhuma mudança.
#
# Mecânica nova (database/schema_upload_periodo.sql, rodar manualmente no
# Supabase — ALTER + backfill + índice):
#   - notas.vigente (bool, novo): a trava de duplicidade migra de nível de
#     UPLOAD pra nível de LINHA. Backfill obrigatório junto com o ALTER
#     (senão o DEFAULT true da coluna nova faz voltar a aparecer notas de
#     uploads já 'substituido' antes desta versão).
#   - uploads_historico.periodo_ini/periodo_fim (novo, só preenchido em
#     uploads de VP/EE daqui pra frente) — auditoria do período coberto.
#   - idx_uploads_historico_ativo_unico (schema_upload_unico.sql) passa a
#     excluir VP/EE — pra essas 2 disciplinas, ter vários uploads 'ativo'
#     simultâneos (um por período já enviado) virou o normal, não bug.
#     RASF/RASF_BASE/TRATAMENTO continuam com a proteção de sempre.
#   - Pra VP/EE, uploads_historico.status vira só auditoria (fica 'ativo'
#     pra sempre depois de criado — um upload novo não substitui mais um
#     upload antigo inteiro, só o período que ele cobre).
#
# Código:
#   - modules/data_uploader.py::_calcular_periodo() (novo) — min/max de
#     data_nota de um recorte por Gerência, ignorando nulos (nota sem data
#     é inserida normalmente, mas nunca é "protegida" nem "arquivada" por
#     nenhum recorte de período).
#   - _executar_upload_gerencia(): Etapa 1 deixa de arquivar o upload
#     'ativo' anterior inteiro e passa a arquivar (vigente=false) só as
#     notas vigentes com data_nota dentro do período detectado; bloqueia
#     com erro claro se nenhuma linha tiver data_nota válida (sem período
#     não dá pra substituir com segurança).
#   - _render_preview(): novo bloco "🗓️ Período detectado" por Gerência
#     (um arquivo pode trazer mais de uma) mostrando o período e, via nova
#     database/queries.py::contar_impacto_periodo(), quantas notas
#     vigentes hoje seriam substituídas vs. preservadas — pedido do Julio
#     de "mostrar e pedir confirmação antes de gravar".
#   - database/queries.py::get_notas_gerencia(): troca o filtro de leitura
#     de "upload_id pertence a um upload ativo" (_upload_ids_ativos) pra
#     `vigente=true` direto. Fronteira limpa: essa função só é usada pela
#     tabela `notas` (VP/EE) — _upload_ids_ativos() continua exatamente
#     igual, usada só por get_tratamento_gerencia (e pelos clones em
#     queries_rasf.py/queries_baseline.py), sem nenhum código bifurcado.
#   - modules/admin_panel.py::_render_secao_resolver_duplicados(): parava
#     de detectar "2+ uploads ativos pra mesma Gerência+Disciplina" como
#     bug e apagava os mais antigos — isso é agora o ESPERADO pra VP/EE,
#     então a ferramenta passa a ignorar essas 2 disciplinas (continua
#     cobrindo RASF/RASF_BASE/TRATAMENTO normalmente).
#   - modules/admin_panel.py::_render_aba_gestao_dados(): texto do aviso
#     deixa explícito que o "apagar notas" manual (reprocessamento) zera
#     TODOS os períodos, não só o upload mais recente — antes isso já era
#     verdade implicitamente, agora fica mais importante dizer, já que o
#     normal passa a ser vários períodos coexistindo.
#
# Pendência CONHECIDA e aceita por ora (documentada em
# schema_upload_periodo.sql, não bloqueia esta versão): sem o índice único
# cobrindo VP/EE, dois uploads simultâneos pro MESMO período (duplo-clique,
# ou dois admins subindo ao mesmo tempo) não são mais barrados pelo banco
# como eram antes. Uma trava de verdade exigiria mover "arquivar período +
# inserir lote" pra uma função Postgres (RPC) com pg_advisory_xact_lock
# (seria a 1ª RPC do projeto) — mais trabalho pra um risco do mesmo tamanho
# do que já era aceito no modelo antigo (ver comentário em
# schema_upload_unico.sql). Fica registrado pra retomar se um dia fizer
# falta na prática.
#
# Testado: py_compile de todos os arquivos tocados; simulação em memória
# (sem Supabase real, fora do alcance deste sandbox) reproduzindo a mesma
# lógica de arquivar-por-período + inserir usada no app — upload A (base
# 2008-2026) → upload B (só set/2026): notas fora do período preservadas,
# notas de dentro do período arquivadas e substituídas pelas novas,
# reupload do mesmo período é idempotente (não duplica), nota sem
# data_nota nunca é tocada por nenhum arquivamento por período. NÃO
# validado contra o Supabase real nem em produção — pedir ao Julio pra
# rodar o schema_upload_periodo.sql manualmente (ALTER + backfill) ANTES
# de fazer o primeiro upload de Notas nesta versão, e confirmar visualmente
# depois: subir uma base completa, depois subir só um período e conferir
# que só aquele período mudou.
# MAJOR -- mudança de schema de banco + reorganização do fluxo de upload
# de Notas (VP/EE).
#
# 15.1.0 (2026-10-05): upload de Notas (VP/EE) passa a ser UPSERT por nota.
# O modelo da 15.0.0 arquivava (vigente=false) as notas do período e
# INSERIA tudo de novo, sem nunca apagar: em 04/10/2026 a tabela `notas`
# tinha 412.650 linhas pra 46.226 vigentes (379 MB de 467 MB do banco,
# quase no limite de 500 MB do plano Free do Supabase).
#   - modules/data_uploader.py::_executar_upload_gerencia(): upsert pela
#     chave (gerencia, disciplina, numero_nota) — nota existente é
#     atualizada na mesma linha, nota nova é inserida; depois apaga as
#     notas do período que não vieram no arquivo (upload_id != atual) —
#     mesmo efeito visível do arquivamento antigo, sem deixar lixo. Nota
#     repetida no próprio arquivo: fica a última (upsert não aceita a mesma
#     chave 2x no lote).
#   - database/schema_notas_upsert.sql (rodar manualmente no Supabase):
#     apaga as arquivadas, deduplica as vigentes, cria a constraint única
#     que o upsert usa. Sem a constraint o upsert falha ANTES de mexer em
#     qualquer nota (seguro publicar o código antes do SQL).
# MINOR -- mesma tela, mesmo resultado visível; muda só a persistência.
#
# 16.0.0 (2026-10-09): aba nova "🛤️ Prospecção Itirapina" — prospecção de
# dormentes do trecho Itirapina–Triagem (Malha Central, entra na MRS em
# 2027), com mapa de calor linear no KM real, matriz SB × indicador,
# ranking, tabela e upload da planilha dentro da própria aba.
#   - Acesso por e-mail, não por perfil: julio.paz@mrs.com.br fixo
#     (auth/permissions.py::DONO_PROSPECCAO) + quem o admin liberar em
#     Painel Admin → Configurações → "Acesso à Prospecção Itirapina"
#     (config global `acesso_prospeccao_itirapina`, lista de e-mails).
#   - Relatório de Velocidade do SRM (PDF por rota) lido por
#     core/parser_relatorio_velocidade.py (pdfplumber, nova dependência):
#     VMA por trem-tipo, restrições A/B, observações. core/analise_
#     velocidade.py calcula velocidade praticada = min(VMA, restrições A),
#     tempo perdido por passagem e cruza restrições × segmentos de
#     dormentes por Sub + linha + KM. Dashboard com unifilar (velocidade,
#     restrições, faixa de dormentes), Pareto de motivos e dispersão
#     dormentação × velocidade.
#   - SQL (rodar manualmente no Supabase): tabelas
#     `prospeccao_dormentes` e `relatorio_velocidade`; sem elas a aba avisa
#     e não quebra.
#   - Sem mapa geográfico: o KMZ de marcos não cobre o trecho.
#   - (27/10, ainda dentro da 16.0.0, não publicada) Aba renomeada para
#     "Itirapina–Pederneiras · Marco Zero" (PROMPT v3.1): dados versionados
#     por BASE (trecho_bases com
#     marco zero 26/10/2026 e base congelada somente leitura; base_id em
#     prospeccao_dormentes/relatorio_velocidade; tabelas novas de lastro,
#     fixação, trilho, defeitos_via, transit_time, inspeções + mídias por
#     link, referências e trecho_indicadores). Parsers novos (Rev 1 de
#     campo, defeitos Rumo/Vagão, transit time SRM, inspeção + manifest),
#     core/analise_trecho.py (regras do trecho, Vagão × restrição × limite
#     de geometria), core/indicadores_trecho.py (foto por base), subabas
#     Evolução/Defeitos/Transit time/Inspeção, unifilar com pátios,
#     defeitos/km, Vagão e inspeção, Upload por base com Congelar (só o
#     dono). core/ui_evolucao.py extraído de evolucao_malha.py (cards ▲▼).
#     Testes de aceitação: tests/test_trecho_marco_zero.py (19, sobre
#     fixtures fora do git). Seed: scripts/seed_trecho_itirapina.py.
#     Tabelas do trecho isoladas com prefixo itp_ num script único,
#     database/schema_itirapina.sql — não se misturam com as tabelas da
#     malha MRS (as cargas no formato MRS seguem nas tabelas normais).
# MAJOR -- tela nova + schema novo.
#
# 17.0.0 (2026-10-19): remove o "Modo TV" (pedido do Julio: não funcionava
# como deveria) e grava os alertas em lotes. (16.0.0 fica reservada para
# a aba Prospecção Itirapina, em desenvolvimento em paralelo.)
#   - modules/modo_tv.py removido; saem a rota 'modo_tv' (app.py), o botão
#     "📺 Modo TV" da sidebar (modules/home.py), can_access_modo_tv/
#     require_modo_tv (auth/permissions.py) e o checkbox "Acesso ao Modo TV"
#     do Painel Admin (criar/editar usuário). A coluna usuarios.acesso_tv
#     continua no banco (sem uso) para não exigir mudança de schema.
#   - core/alertas.py::persistir_alertas grava em lotes de até 50 alertas
#     ou ~1 MB de JSON (antes: um upsert único). Com o `detalhes` de RJ/SP
#     VP passando de 1 MB por alerta, o upsert único estourava o
#     statement_timeout de 8 s (erro 57014, "recálculo de alertas falhou"
#     após o upload) e os alertas dessas gerências não atualizavam desde
#     setembro. _status_por_chave também consulta em lotes.
# MAJOR -- tela removida.
#
# 17.0.1 (2026-10-19): correções da revisão do Astra no 17.0.0.
#   - core/alertas.py::_status_por_chave deixa a falha da consulta subir em
#     vez de devolver {} -- com {} todo alerta existente ia como 'novo' e
#     rebaixava os vistos/resolvidos. Agora, se a consulta falha, nada é
#     gravado.
#   - Falha de um lote depois de outros gravados sobe
#     PersistenciaParcialAlertas ("X de Y gravados; recalcule de novo") em
#     vez de um erro igual ao de falha total. O botão "Recalcular" da tela
#     de Alertas mostra o erro na tela em vez de traceback.
#   - _lotes_por_tamanho mede bytes UTF-8 + vírgulas/colchetes (antes media
#     caracteres de cada item e o lote podia passar um pouco de 1 MB).
#   - scripts/importar_usuarios_planilha.py não grava mais acesso_tv.
# PATCH -- bugfix, sem mudança de fluxo.
#
# 17.0.2 (2026-10-27): upload do export Vagão de Via na aba Itirapina falhava
# com 22P02 'invalid input syntax for type smallint: "96.0"'.
#   - database/queries_prospeccao.py::_json_safe manda float sem parte
#     fracionária como int: coluna inteira com célula vazia vira float no
#     pandas (vel_max_classe_kmh, dias_ativo, numero_viagem...) e o Postgres
#     recusa "96.0" em INT/SMALLINT. Vale para todas as gravações itp_.
# PATCH -- bugfix, sem mudança de fluxo.
#
# 17.1.0 (2026-10-27): Itirapina fase 2 · F0 — correções da revisão em
# produção (PROMPT_VSCode_Sentinel_Itirapina_OnePage_v1, seção 1).
#   - SB pelo km: core/analise_trecho.py::SB_FAIXAS (16 SBs da Rumo) +
#     sb_pelo_km/preencher_sb. A Rev 1 não tem SB → tabela de segmentos com
#     "None" e matriz SB / mapa SB × grupo vazios. Agora prospecção, defeitos
#     e inspeção completam a SB vazia pelo km; faixas_sb usa a referência da
#     Rumo (não mais a prospecção). Tabela itp_sb_faixas (seed) prevalece.
#     Efeito: defeitos sem equipamento casado (339 no export curto) passam a
#     contar na SB do km — ZPD-ZFJ 188/km é a SB mais densa, igual à SB da
#     própria Rumo no export do Vagão.
#   - Restrições A: o Dashboard filtrava por linha/bitola (28) e a Evolução
#     não (30). restricoes_trecho é a fonte única; KPI "30 · 14 via · 16 ANTT".
#   - Evolução: com 1 base, cards em vez de gráfico (eixo em ms); eixo X
#     sempre data mm/aaaa.
#   - Vagão: export sem nº de viagem (Defeitos SUB 78) mostra aviso em vez de
#     selectbox vazio / "Viagem None".
#   - database/schema_itirapina_fase2.sql (rodar manualmente): itp_sb_faixas,
#     itp_plano, itp_metas, itp_execucao, itp_restricoes_eventos. Seed
#     estendido (sb_faixas, plano a partir da Engenharia, metas).
#   - core/plano_itirapina.py: leitura do plano (equipamento repetido na
#     mesma linha tem as quantidades somadas — 78/300818-302202tg, 158 + 14)
#     e avanço do travamento × execução.
# MINOR -- schema novo, sem mudança de fluxo para as outras telas.
#
# 17.2.0 (2026-10-27): Itirapina fase 2 · F1 — subaba 🔧 Execução.
#   - modules/itirapina/execucao.py: avanço do travamento (% do trecho,
#     pontos C/T e Top 20 concluídos com ≥ 90%, dias de equipe a 70
#     dorm/dia), troca de dormente acumulada × plano linear até o prazo da
#     meta, totais por atividade e mês, tabela com exclusão (quem faz upload).
#   - core/parser_execucao.py: planilha-modelo (📥 Baixar modelo) com
#     cabeçalho fixo; atividade por código ou rótulo; km 285,1 / 285+100 /
#     metros; linha vazia = LP; equipamento vazio calculado pelo km.
#   - database/queries_trecho.py: get_execucao / salvar_execucao (upsert pela
#     chave natural) / apagar_execucao / salvar_metas. Metas editáveis na
#     própria subaba (itp_metas; o seed não sobrescreve meta ajustada).
# MINOR -- tela nova.
#
# 17.3.0 (2026-10-27): Itirapina fase 2 · F2 — subaba 🎯 Travamento.
#   - modules/itirapina/travamento.py: mapa de calor por equipamento (LP em
#     cima, LD embaixo) com 7 indicadores de cor e escala Slide (10/20/30/40%)
#     / Meta 20% / Personalizada (4 limiares + color pickers); filtros tipo,
#     linha, SB, raio máx., taxa mín., com/sem restrição; pontos C/T
#     sombreados; Top N (5–20) numerado e quadro curvas | tangentes com
#     travamento × executado e dias de equipe; ficha do equipamento por
#     clique (on_select) ou lista, com "Ver no unifilar" (session_state
#     itp_km, usado na F3).
#   - core/plano_itirapina.py: top_n (LP, travamento desc, desempate taxa —
#     reproduz o Top 10 do estudo), pontos_criticos (janela com a maior soma
#     de inservíveis, sem reaproveitar equipamento — reproduz C1, T1 e T2; os
#     demais tiveram ajuste manual, por isso o mapa usa os oficiais por
#     padrão) e quadro_equipamentos (plano × base × defeitos × restrições ×
#     execução).
#   - core/cores_itirapina.py: paleta única (app e exportação).
# MINOR -- tela nova.
#
# 17.4.0 (2026-10-27): Itirapina fase 2 · F3 — subaba 🛤️ Unifilar navegável.
#   - modules/itirapina/navegacao.py: janela de km única da aba em
#     session_state["itp_km"] (slider = fonte da verdade); "Ir para km"
#     (±1 km), atalhos (pátio, SB, ponto C/T, Top 10, restrição), ◀ ▶ e
#     "Trecho inteiro" por callback (on_change/on_click — o slider não pode
#     mudar depois de desenhado). Painel "O que tem neste trecho" (Resumo,
#     Restrições com "quem resolve", Defeitos + Excel, Dormentes/equipamentos,
#     Inspeção) e ficha do equipamento por clique na barra de dormentes.
#   - modules/itirapina/unifilar.py: nível de detalhe pela janela (> 30 km
#     agregado; 5–30 km rótulos "vel · motivo" em até 3 trilhos; ≤ 5 km cada
#     defeito como ponto — Scattergl acima de 1.000 — e código SIV/raio nos
#     dormentes); rótulos C/T só dentro da janela; altura até 900 px;
#     legenda acima da área do gráfico.
#   - modules/itirapina/inspecao.py: cards extraídos em render_cards_inspecao.
# MINOR -- tela nova.
#
# 17.5.0 (2026-10-27): Itirapina fase 2 · F4 — eventos de restrição e
# indicadores derivados.
#   - core/eventos_restricao.py: comparar_restricoes(anterior, atual) gera
#     'retirada' / 'nova' / 'alterada' casando linha + km_de (± 20 m) +
#     código do motivo (a Seq da Rumo muda entre relatórios); grupo
#     'ANTT/terceiros' = códigos 503/185/502, resto 'via'. motivo_legivel
#     (509/092 via desnivelada, 204 torção, 050 junta com taco...).
#   - Upload do Relatório de Velocidade grava itp_restricoes_eventos contra a
#     base anterior mais recente com relatório; subaba Restrições mostra o
#     histórico.
#   - core/indicadores_trecho.py: km_restrito_via e tempo_marcha_prat_min na
#     foto; derivados(foto_mz, foto_atual, ...) = minutos ganhos por trem,
#     horas de trem/mês (× trens válidos/mês dos 3 últimos meses), km
#     liberados (restrição de via), Δ velocidade praticada, Δ taxa,
#     retiradas, defeitos eliminados (por defeito_id) e avanço do travamento.
# MINOR -- funcionalidade nova.
#
# 17.6.0 (2026-10-27): Itirapina fase 2 · F5 + F6 — 🏁 One Page e exportação.
#   - core/onepage.py::montar_onepage (puro): um dict com tudo que a página
#     mostra; tela e exportação leem o MESMO dict. Modos 'evolucao' (marco
#     zero × base selecionada, cards antes → agora com cor pelo sentido bom)
#     e 'partida' (só o marco zero: valor + meta, sem setas, bloco ⑤ = O
#     plano). Mérito da Manutenção (tempo de marcha, velocidade praticada,
#     restrições de VIA) em destaque à esquerda; ANTT/terceiros e transit
#     time ("inclui circulação e pátio") separados.
#   - core/onepage_textos.py: frases com limiar mínimo; número que piorou
#     nunca vira frase (só aparece no card, em vermelho).
#   - modules/itirapina/onepage.py: cards, ① esquemático das restrições
#     (via vermelho / ANTT laranja / retirada verde riscada, rótulos em
#     trilhos), ② dormentação (fino = marco zero), ③ transit time mensal
#     (mediana e média, marco zero e programado), ④ travamento C/T + bolinhas
#     do Top 10, ⑤ o que fizemos + frases, próximos passos e segurança.
#   - core/onepage_render.py (matplotlib, sem kaleido/Chrome): A4 paisagem
#     200 dpi (2338 × 1654 px); PNG, PDF e PPTX 16:9 (imagem + frases nas
#     notas). modules/itirapina/exportar_onepage.py: "Preparar exportação" +
#     3 downloads OnePage_Itirapina_Pederneiras_aaaa-mm-dd.ext.
#   - requirements.txt: matplotlib, python-pptx.
#   - Subabas na ordem da fase 2: One Page · Unifilar · Travamento ·
#     Evolução · Restrições · Defeitos · Transit · Inspeção · Execução ·
#     Segmentos (+ Dashboard e Dormentes antigos no fim).
# MINOR -- tela nova.
#
# 17.7.0 (2026-10-28): Itirapina — "menos é mais": desempenho, telas enxutas e
# One Page em Plotly (pedido do Julio: aba densa e lenta; mesma biblioteca do
# resto do app; One Page mais profissional).
#   - Desempenho: st.tabs desenhava as 13 subabas a cada clique (a One Page
#     sozinha carregava 2 bases e 5 gráficos). Agora um seletor de visão
#     desenha só a escolhida, dentro de um st.fragment; carregar_base,
#     carregar_referencias, foto de indicadores, quadro do Travamento, figura
#     do Trecho por janela e One Page ficam em st.cache_data
#     (dados.limpar_caches_trecho() limpa tudo depois de upload/metas).
#   - 13 subabas → 6 visões: 🏁 One Page · 🛤️ Trecho (absorve Dashboard,
#     Restrições e Defeitos; painel Restrições · Defeitos · Vagão sem
#     restrição · Equipamentos) · 🎯 Travamento (absorve Dormentes; 4
#     números, mapa com 3 opções de cor, Top 10, ficha por clique) · 📈
#     Evolução (8 indicadores, mudanças de restrição, transit time) · 📷
#     Inspeção · ⚙️ Dados (carregar arquivos, execução, metas, exportar).
#     Saem: cores personalizadas, 6 filtros, Top N variável, recalcular
#     pontos, ◀ ▶, faixas Restr. B/Vagão/Inspeção do unifilar, tabelas por
#     SB, Pareto, dispersão, boxplot do transit.
#   - One Page: core/onepage_fig.py — figura Plotly única 16:9 (1280 × 720):
#     faixa de título, 5 indicadores grandes (restrições de via, velocidade
#     praticada, ganho/perda por trem, trecho travado com barra, transit time),
#     o trecho (restrições + dormentação no mesmo eixo de km; só as de via
#     com rótulo), travamento dos 7 pontos e 3 destaques. PNG 2560 × 1440
#     pelo botão de câmera do gráfico (no navegador) e HTML interativo.
#   - Removidos: core/onepage_render.py (matplotlib), exportar_onepage.py,
#     modules/itirapina/defeitos.py e transit.py; requirements sem
#     matplotlib e python-pptx.
# MINOR -- telas reorganizadas.

# 17.9.0 (2026-11-26): Visão Gerencial mostra o que está EM ABERTO (pedido do
# Julio). (17.8.0 fica com a branch perf/cache-dados, ainda não mergeada.)
#   - Aberta = status_final "Aberto" (sem ele, status_usuario ABER).
#   - "Quantidade por Criticidade" vira "Total de Notas Gerência — em aberto",
#     com cartões das notas Muito Alta em cima (o que é, coordenação, local,
#     desde quando).
#   - "Status Concluída — Ordem" sai; entra "Visão por Coordenação": barras
#     por criticidade + tabela com % diagnosticado e pendentes.
#   - Tipo de Inspeção e Quadro Resumo: só abertas. Código de Anomalia: chave
#     "Somente notas em aberto" já ligada. Período e Planejado × Realizado
#     seguem com o filtro inteiro (comparam abertura × encerramento).
#   - core/glossarios.py: NOME_COORDENACAO + nome_coordenacao(centro_trab).
#   - Revisão do Astra: prioridade fora das 4 oficiais (vazia, "5-Muito baixa")
#     entra como "Outras/Sem prioridade" nas barras (antes sumia do gráfico);
#     Visão Geral calcula o diagnóstico de SP e VP (cada uma com sua base de
#     Tratamento) para mostrar % diagnosticado por coordenação.
# MINOR -- funcionalidade nova na tela existente.

# 17.10.0 (2026-11-26): a Visão Gerencial deixa de travar em "só abertas" —
# marcar concluídas no filtro não mudava os gráficos (relato do Julio).
#   - Filtro novo na barra lateral "📌 Situação da nota" (Aberta/Encerrada),
#     padrão só Aberta; regra única em core/diagnostico.mascara_nota_aberta
#     (status_final "Aberto"; sem ele, status_usuario ABER).
#   - Vale para todas as abas da Gerência e da Visão Geral; "Limpar" volta
#     para só Aberta.
#   - Visão Gerencial segue o filtro: sai o toggle do Código de Anomalia;
#     cartões Muito Alta mostram abertas primeiro e marcam as encerradas.
#   - Revisão do Astra: Período e Planejado × Realizado usam os filtros sem a
#     Situação (com só Aberta, as encerradas zeravam).
# MINOR -- filtro novo.

# 17.11.0 (2026-11-26): um filtro só (pedido do Julio) — sai "📌 Situação da
# nota"; o 📋 Status Base VP/EE já vem marcado só em ABER — Aberta (sem ABER
# nos dados, marca tudo). "Aberta" na Visão Gerencial passa a ser a mesma
# regra (status_base_efetivo = ABER), incluindo notas ABER que aguardam
# baixa no SAP. Período e Planejado × Realizado usam os filtros sem o
# Status Base.
#   - Cartões das notas Muito Alta viram tabela (Nota, Status, O que é,
#     Descrição, Coordenação, Local, Pátio, Aberta em, Dias em aberto).
# MINOR -- padrão de filtro.

# 17.12.0 (2026-12-04): malhas de dormentes da Engenharia na tela (pedido
# do Julio) — Malha N = N inservíveis seguidos entre 2 bons; dormentes =
# N × ocorrências (Σ bate com os 58.420 inservíveis da planilha de jun/2026).
#   - 🛤️ Trecho: aba "Malhas ≥3" no painel da janela — M1..M10+ por
#     equipamento, em dormentes ou ocorrências, com TOTAL, densidade/km e Excel.
#   - 🎯 Travamento: "Cor por" ganha "Malhas ≥3/km"; ficha do equipamento
#     mostra M1..M10+; quadro "Malhas por região" por SB ou ponto crítico.
#   - Cálculo em core/malhas_dormentes.py (puro, sem Streamlit).
# MINOR -- funcionalidade nova em telas existentes.

# 17.13.0 (2026-12-07): pedidos do Julio para o trecho Itirapina–Pederneiras.
#   - 🛤️ Trecho: os 5 relatórios do painel da janela (Restrições, Defeitos,
#     Vagão sem restrição, Equipamentos, Malhas) ganham a SB na última coluna
#     (tela e Excel). Na de Restrições a SB vem da faixa de km das SBs.
#   - 📥 Guia de campo (HTML): botão na aba Trecho gera um arquivo único, sem
#     biblioteca externa (abre sem internet, pensado para celular), com o
#     Trecho + a Inspeção km a km — SB, pátio, velocidade, restrições via ×
#     ANTT, dormentes por equipamento, defeitos ativos (filtro por grupo,
#     link de mapa quando há lat/long) e inspeções — mais o mapa do trecho e
#     a aba "Pontos principais": Top 10 curvas, Top 10 tangentes, restrições
#     ANTT e de via, pontos C/T. Cálculo em core/guia_campo.py (puro), modelo
#     em core/guia_campo_modelo.html (assets/ fica fora do git).
# MINOR -- funcionalidade nova em tela existente.

# 17.14.0 (2026-12-07): lançamento de campo dentro do Guia de campo (pedido
# do Julio) — o técnico registra no celular o que encontra e gera o Excel no
# próprio aparelho, sem internet. Um lançamento = uma futura nota SAP.
#   - Aba "Lançar" no HTML + atalhos "Lançar neste km" e "lançar" em cada
#     defeito. Km + linha preenchem SB, pátio, equipamento SIV e classe de
#     velocidade. Responsável pedido uma vez. Editar, excluir, contador.
#   - Catálogo de anomalias das notas VP reais (database/queries_trecho.
#     get_catalogo_anomalias), só famílias de via; reserva = glossário.
#   - Geometria: medidas em mm × limite da classe da VMA do km
#     (itp_limites_geometria); só o que passa do limite vira lançamento, com
#     prioridade sugerida (regra em core/guia_campo.REGRA_PRIORIDADE).
#   - GPS e fotos opcionais (o Excel leva o nome do arquivo da foto).
#   - Lançamentos ficam no aparelho (localStorage, chave fixa: Guia novo não
#     apaga); "Gerar Excel" marca como exportado, não apaga.
#   - Excel sem biblioteca (XML + ZIP sem compressão): aba 1 = modelo de
#     carga do SAP (COLUNAS_SAP), aba 2 = detalhe para o Sentinel.
#   - No app o guia passa a ser montado sob pedido ("Preparar").
#   - NÃO grava nada na tabela notas. A volta dos lançamentos para o Sentinel
#     (tabela própria + upload) fica para a próxima versão.
# MINOR -- funcionalidade nova em tela existente.

# 17.14.1 (2026-12-07): Guia de campo — o Chrome do Android não libera o GPS
# para arquivo aberto do aparelho (só para página https), relato do Julio no
# teste em campo. A aba "Lançar" ganha o campo "Cole as coordenadas" (aceita
# o que o Google Maps copia: decimal ou graus/minutos/segundos) e só mostra o
# botão "Usar o GPS do celular" quando o navegador entrega o GPS.
# PATCH -- correção pontual.

# 17.15.0 (2026-12-07): Guia de campo com GPS automático — versão https. O
# Chrome só libera o GPS em página https, então o guia passa a ter um endereço
# (GitHub Pages, repositório público só com o programa, sem dado nem nome da
# empresa). O técnico abre o endereço, escolhe uma vez o arquivo do Guia
# baixado aqui, e os dados ficam guardados no aparelho; depois abre sem
# internet e pode ir para a tela inicial. O arquivo único continua valendo
# (com colar coordenadas). Publicar: scripts/gerar_guia_web.py <pasta>.
# MINOR -- funcionalidade nova em tela existente.

# 17.16.0 (2026-12-07): lançamentos de campo voltam para o Sentinel, e o Guia
# ganha o botão "Enviar". Decisões do Julio: OneDrive (os técnicos têm o app) e
# só os lançamentos no Sentinel, sem fotos.
#   - Guia (página https): "Enviar" manda o Excel + as fotos pelo compartilhar
#     do Android (o técnico escolhe a pasta do OneDrive). As fotos ficam
#     guardadas reduzidas (1600 px) no Guia até o envio e saem 7 dias depois.
#     Celular que não compartilha .xlsx manda as mesmas abas em .csv.
#   - ⚙️ Dados → "Lançamentos de campo": carrega os Coleta_ITP_….xlsx/.csv
#     (core/parser_coleta.py) na tabela nova itp_coleta_campo — rodar
#     database/schema_itirapina_coleta.sql no Supabase. Recarregar não duplica.
#   - 🛤️ Trecho: aba "Lançamentos de campo" no painel da janela.
# Nada disso grava em `notas`.
# MINOR -- funcionalidade nova em tela existente.

# 17.16.1 (2026-12-07): Guia de campo — "Enviar" falhava no Android ("o celular
# não deixou enviar", teste do Julio). Causa provável: o compartilhar do Chrome
# recusa .xlsx e só avisa na hora do envio (não confirmado no aparelho). O
# combinado segue valendo — Excel + fotos para o OneDrive: o Enviar tenta o
# .xlsx; se o Chrome recusar, aparece "Enviar agora" (compartilha no próprio
# toque); se recusar de novo, é o .xlsx que aquele celular não compartilha, e o
# toque seguinte manda as duas abas em .csv (…_SAP.csv e …_Sentinel.csv, no
# formato que o Excel em português abre). O celular lembra e, dali em diante,
# manda em .csv direto. A mensagem de falha passa a mostrar o motivo.
# PATCH -- correção pontual.

# 17.16.2 (2026-12-08): Painel Admin → Usuários → "Editar / Desativar" caía com
# ValueError ao selecionar um usuário (caso real: usuário da FS). O campo
# Gerência (e o Perfil, mesmo risco) procurava o valor do banco na lista fixa
# com .index(); valor fora dela — espaço sobrando, minúscula, nulo/NaN ou sigla
# legada — derrubava a tela. Agora o valor é normalizado (strip + maiúscula) e,
# se ainda assim não estiver na lista, entra como opção extra em vez de quebrar
# (e não é apagado ao salvar outro campo). O valor exato gravado para o usuário
# da FS não foi conferido no banco.
# PATCH -- correção pontual.

# 17.17.0 (2026-12-08): Guia de campo — o Excel passa a sair no padrão de carga
# do SAP que o Julio trouxe ("Carga SAP.xlsx", aba "Carga de Dados Padrão SAP",
# 21 colunas). Decisões dele: TIPO DE NOTA sempre CT; TIPO DE ATIVIDADE YRD;
# GRUPO ATIVO fixo OUTROS; ATIVO e ATIVO SAP vazios por enquanto; PÁTIO pelas
# referências do trecho. Novas: CÓD ANOMALIA (código separado da anomalia),
# TITULO ("KM<km> - <anomalia>") e DESCRIÇÃO SAP (texto montado sozinho com
# equipe, matrícula, coordenação, grupo, descrição, km, curva/tangente e
# quantidade). Saem ANEXOS, OBSERVAÇÃO e Tipo de Item (SB, linha, GPS e fotos
# continuam na aba Sentinel). A lista de anomalias do celular = as das notas
# em produção + os códigos de via da aba VP que ainda não apareceram em nota
# (core/anomalias_sap.py; entra a família DC, dormente de concreto).
# MINOR -- funcionalidade nova em tela existente.

APP_VERSION = "17.17.0"
