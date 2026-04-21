-- RxPipeline SQL Server schema.
-- Run once against the target database before first pipeline run.
-- Idempotent: safe to re-run; table creation is guarded.

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

-------------------------------------------------------------------------------
-- rx_prescriptions: core extracted prescription data.
-- Unique constraint on (RXNO, DATEF) is what MERGE targets for dedup.
-------------------------------------------------------------------------------
IF OBJECT_ID('dbo.rx_prescriptions', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.rx_prescriptions (
        id                  INT IDENTITY(1,1) PRIMARY KEY,
        source_file         NVARCHAR(500)  NOT NULL,
        email_message_id    NVARCHAR(500)  NOT NULL,
        processed_at        DATETIME2      NOT NULL DEFAULT SYSUTCDATETIME(),

        -- 23 extracted pharmacy columns
        RXNO                NVARCHAR(50),
        PATIENTNAME         NVARCHAR(255),
        DRUGNAME            NVARCHAR(500),
        DAYS                SMALLINT,
        TOTALRXAMOUNT       DECIMAL(10,2),
        DRGTYPE             NVARCHAR(50),
        BRAND               NVARCHAR(10),
        DAW                 NVARCHAR(10),
        RXORGIN             NVARCHAR(50),
        PRESNAME            NVARCHAR(255),
        STATUS              NVARCHAR(50),
        DATEF               DATE,
        REFILLAUTH          NVARCHAR(50),
        DATEO               DATE,
        PATDOB              DATE,
        PATSEX              NVARCHAR(10),
        LOTNO               NVARCHAR(100),
        PATTYPE             NVARCHAR(50),
        CLASS               NVARCHAR(100),
        PRESNPI             NVARCHAR(20),
        PRESLIC             NVARCHAR(50),
        IS340B              NVARCHAR(5),
        QUANT               DECIMAL(10,3),

        CONSTRAINT uq_rx_datef UNIQUE (RXNO, DATEF)
    );

    CREATE INDEX ix_rx_rxno    ON dbo.rx_prescriptions (RXNO);
    CREATE INDEX ix_rx_datef   ON dbo.rx_prescriptions (DATEF);
    CREATE INDEX ix_rx_msg_id  ON dbo.rx_prescriptions (email_message_id);
END
GO

-------------------------------------------------------------------------------
-- email_watermark: tracks every processed email so incremental mode can pick
-- up from MAX(received_datetime) and initial mode can skip duplicates.
-------------------------------------------------------------------------------
IF OBJECT_ID('dbo.email_watermark', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.email_watermark (
        id                  INT IDENTITY(1,1) PRIMARY KEY,
        email_message_id    NVARCHAR(500)  NOT NULL UNIQUE,
        subject             NVARCHAR(1000),
        received_datetime   DATETIME2      NOT NULL,
        rows_inserted       INT            NOT NULL DEFAULT 0,
        status              NVARCHAR(20)   NOT NULL
            CHECK (status IN ('success', 'partial', 'failed')),
        processed_at        DATETIME2      NOT NULL DEFAULT SYSUTCDATETIME(),
        error_detail        NVARCHAR(MAX)  NULL
    );

    CREATE INDEX ix_wm_received ON dbo.email_watermark (received_datetime DESC);
END
GO

-------------------------------------------------------------------------------
-- processing_log: one row per pipeline run, for audit and troubleshooting.
-------------------------------------------------------------------------------
IF OBJECT_ID('dbo.processing_log', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.processing_log (
        id                  INT IDENTITY(1,1) PRIMARY KEY,
        run_started_at      DATETIME2      NOT NULL,
        run_completed_at    DATETIME2      NULL,
        mode                NVARCHAR(20)   NOT NULL
            CHECK (mode IN ('initial', 'incremental')),
        emails_scanned      INT            NOT NULL DEFAULT 0,
        emails_processed    INT            NOT NULL DEFAULT 0,
        rows_inserted       INT            NOT NULL DEFAULT 0,
        status              NVARCHAR(20)   NOT NULL
            CHECK (status IN ('running', 'success', 'partial', 'failed')),
        error_detail        NVARCHAR(MAX)  NULL
    );

    CREATE INDEX ix_log_started ON dbo.processing_log (run_started_at DESC);
END
GO
