-- =============================================================
-- BACKUP do campo CODTABELA antes da atualização de 02/07
-- Data de geração: 2026-07-02
-- =============================================================
--
-- PASSO 1: Criar tabela de backup com os valores atuais
-- PASSO 2: Executar o script de UPDATE
-- PASSO 3: Se der problema, usar o ROLLBACK abaixo
-- =============================================================

-- =============================================================
-- PASSO 1 - CRIAR TABELA DE BACKUP (executar ANTES do update)
-- =============================================================

-- Remove backup anterior se existir (cuidado!)
IF OBJECT_ID('dbo.PESSOA_BACKUP_CODTABELA_0207', 'U') IS NOT NULL
    DROP TABLE dbo.PESSOA_BACKUP_CODTABELA_0207;

-- Cria a tabela de backup salvando CODIGO, NOME e CODTABELA atual
SELECT
    CODIGO,
    NOME,
    CODTABELA AS CODTABELA_ORIGINAL,
    GETDATE() AS DATA_BACKUP
INTO dbo.PESSOA_BACKUP_CODTABELA_0207
FROM PESSOA
WHERE CODIGO IN (
    SELECT CODIGO FROM PESSOA
    WHERE CODIGO IS NOT NULL
);

-- Verificar quantos registros foram salvos no backup
SELECT
    COUNT(*) AS TOTAL_REGISTROS_BACKUP
FROM dbo.PESSOA_BACKUP_CODTABELA_0207;

PRINT '>> Backup criado com sucesso na tabela: PESSOA_BACKUP_CODTABELA_0207';
PRINT '>> Agora você pode executar o script de UPDATE com segurança.';

GO

-- =============================================================
-- PASSO 3 - ROLLBACK (executar SOMENTE se precisar reverter)
-- =============================================================
-- Descomente e execute o bloco abaixo para restaurar os valores
-- originais do CODTABELA a partir da tabela de backup.
-- =============================================================

/*

PRINT '>> Iniciando rollback do CODTABELA...';

BEGIN TRANSACTION;

UPDATE P
SET P.CODTABELA = B.CODTABELA_ORIGINAL
FROM PESSOA P
INNER JOIN PESSOA_BACKUP_CODTABELA_0207 B
    ON P.CODIGO = B.CODIGO
WHERE P.CODTABELA <> B.CODTABELA_ORIGINAL;

-- Verificar quantos registros foram revertidos
PRINT '>> Registros revertidos: ' + CAST(@@ROWCOUNT AS VARCHAR(10));

-- Se estiver tudo certo:
-- COMMIT TRANSACTION;

-- Se quiser cancelar o rollback:
-- ROLLBACK TRANSACTION;

*/

-- =============================================================
-- CONSULTAS ÚTEIS
-- =============================================================

-- Verificar diferenças entre o backup e o estado atual:
/*
SELECT
    B.CODIGO,
    B.NOME,
    B.CODTABELA_ORIGINAL,
    P.CODTABELA AS CODTABELA_ATUAL,
    B.DATA_BACKUP
FROM PESSOA_BACKUP_CODTABELA_0207 B
INNER JOIN PESSOA P ON P.CODIGO = B.CODIGO
WHERE P.CODTABELA <> B.CODTABELA_ORIGINAL
ORDER BY B.CODIGO;
*/

-- Contar quantos foram alterados vs. backup:
/*
SELECT
    COUNT(*) AS TOTAL_ALTERADOS
FROM PESSOA_BACKUP_CODTABELA_0207 B
INNER JOIN PESSOA P ON P.CODIGO = B.CODIGO
WHERE P.CODTABELA <> B.CODTABELA_ORIGINAL;
*/

-- Para limpar a tabela de backup quando não precisar mais:
-- DROP TABLE dbo.PESSOA_BACKUP_CODTABELA_0207;
