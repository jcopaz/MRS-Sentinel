-- =============================================================================
-- schema_itirapina_coleta.sql — Lançamentos de campo do Guia (aba "Lançar")
--
-- Rodar UMA vez no SQL Editor do Supabase. Só cria a tabela itp_coleta_campo;
-- não toca em `notas` nem em nenhuma outra tabela.
--
-- Cada linha é um lançamento feito no celular (um lançamento = uma futura nota
-- SAP). Chegam pelo arquivo "Coleta_ITP_....xlsx" (aba Sentinel) carregado em
-- ⚙️ Dados → Lançamentos de campo. Recarregar o mesmo arquivo não duplica:
-- a chave é (id_lancamento, responsavel). Fotos não entram: só o nome delas.
-- Mesmo isolamento das outras itp_: RLS desligado (controle no app).
-- =============================================================================

CREATE TABLE IF NOT EXISTS itp_coleta_campo (
    id BIGSERIAL PRIMARY KEY,
    trecho              VARCHAR NOT NULL DEFAULT 'Itirapina-Triagem',
    id_lancamento       VARCHAR NOT NULL,       -- gerado no celular
    data_hora           TIMESTAMP NOT NULL,     -- hora do celular
    responsavel         VARCHAR NOT NULL DEFAULT '',
    matricula           VARCHAR,
    equipe              VARCHAR,
    km                  DOUBLE PRECISION NOT NULL,
    km_fim              DOUBLE PRECISION,
    linha               VARCHAR,
    sb                  VARCHAR,
    patio               VARCHAR,
    equipamento_siv     VARCHAR,
    geometria_via       VARCHAR,                -- CURVA | TANGENTE | AMV
    familia             VARCHAR,
    codigo_anomalia     VARCHAR,
    anomalia            VARCHAR,
    prioridade          VARCHAR,                -- 1-Muito alta | 2-Alta | 3-Média | 4-Baixa
    prioridade_sugerida VARCHAR,
    quantidade          NUMERIC,
    parametro_geometria VARCHAR,
    medida_mm           NUMERIC,
    limite_mm           NUMERIC,
    classe_velocidade   VARCHAR,
    vma_kmh             NUMERIC,
    texto               TEXT,
    latitude            DOUBLE PRECISION,
    longitude           DOUBLE PRECISION,
    precisao_gps_m      NUMERIC,
    fotos               TEXT,                   -- nomes dos arquivos, separados por "; "
    base_guia           VARCHAR,                -- base do Guia usado no campo
    exportado_em        TIMESTAMP,
    enviado_por         UUID,
    enviado_em          TIMESTAMP DEFAULT NOW(),
    UNIQUE (id_lancamento, responsavel)
);
CREATE INDEX IF NOT EXISTS idx_itp_coleta_campo_km ON itp_coleta_campo (km);

ALTER TABLE itp_coleta_campo DISABLE ROW LEVEL SECURITY;
