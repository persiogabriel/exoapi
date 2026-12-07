-- Script de criação do banco de dados da ExoApi (SQL Server)
-- Execute este script no SSMS ou no Azure Data Studio para criar a estrutura
-- no SQL Server. O projeto executável usa SQLite com as mesmas tabelas
-- (veja o arquivo app/database.py e a seção "Banco de dados" do README).

CREATE DATABASE ExoApi
GO

USE ExoApi
GO

CREATE TABLE Projetos (
    Id INT PRIMARY KEY IDENTITY,
    NomeDoProjeto VARCHAR(150) NOT NULL,
    Area VARCHAR(255),
    Status BIT
)
GO

CREATE TABLE Usuarios (
    Id INT PRIMARY KEY IDENTITY,
    Email VARCHAR(255) NOT NULL UNIQUE,
    Senha VARCHAR(120) NOT NULL
)
GO

-- Usuário de teste (o mesmo do db.sql fornecido pelo professor)
INSERT INTO Usuarios VALUES ('email@sp.br', '1234')
GO

-- Projetos de exemplo
INSERT INTO Projetos (NomeDoProjeto, Area, Status)
VALUES ('Portal do Aluno', 'Educação', 0)
GO

INSERT INTO Projetos (NomeDoProjeto, Area, Status)
VALUES ('Aplicativo de Vendas', 'Comércio', 1)
GO

SELECT Id, NomeDoProjeto, Area, Status FROM Projetos
GO

SELECT * FROM Usuarios WHERE email = 'email@sp.br' AND senha = '1234'
GO
