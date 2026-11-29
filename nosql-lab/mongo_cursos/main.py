from .conexao import obter_banco
from .validacao import preparar_banco, testar_preco_negativo
from .seed import popular
from . import repositorio, relatorios

db = obter_banco()
preparar_banco(db)


def escolher_aluno():
    alunos = list(db.alunos.find())
    for i, a in enumerate(alunos):
        print(i + 1, "-", a["nome"])
    n = int(input("Número do aluno: "))
    return alunos[n - 1]


def escolher_curso():
    cursos = repositorio.buscar_cursos()
    for i, c in enumerate(cursos):
        print(i + 1, "-", c["titulo"], "| vagas:", c["vagas"])
    n = int(input("Número do curso: "))
    return cursos[n - 1]


def escolher_matricula(aluno):
    mats = list(db.matriculas.find({"aluno_id": aluno["_id"]}))
    for i, m in enumerate(mats):
        curso = db.cursos.find_one({"_id": m["curso_id"]})
        print(i + 1, "-", curso["titulo"], "|", m["progresso"], "%")
    n = int(input("Número da matrícula: "))
    return mats[n - 1]


def buscar():
    categoria = input("Categoria (Enter = todas): ") or None
    preco = input("Preço máximo (Enter = sem limite): ")
    tag = input("Tag (Enter = qualquer): ") or None
    preco_max = float(preco) if preco else None
    for c in repositorio.buscar_cursos(categoria, preco_max, tag):
        print("-", c["titulo"], "|", c["categoria"], "| R$", c["preco"], "| vagas:", c["vagas"])


def matricular():
    aluno = escolher_aluno()
    curso = escolher_curso()
    print(repositorio.matricular_aluno(aluno["_id"], curso["_id"]))


def progresso():
    mat = escolher_matricula(escolher_aluno())
    valor = float(input("Novo progresso (0-100): "))
    print(repositorio.atualizar_progresso(mat["_id"], valor))


def avaliar():
    mat = escolher_matricula(escolher_aluno())
    nota = int(input("Nota (1-5): "))
    print(repositorio.avaliar_matricula(mat["_id"], nota))


def mostrar_relatorios():
    print("\n1) Receita por categoria")
    for r in relatorios.receita_por_categoria():
        print("  ", r["_id"], "|", r["matriculas"], "matrículas | R$", round(r["receita"], 2))
    print("\n2) Ranking de notas")
    for r in relatorios.ranking_notas():
        print("  ", r["titulo"], "| média", round(r["media"], 2), "(%d avaliações)" % r["avaliacoes"])
    print("\n3) Alunos por curso")
    for r in relatorios.alunos_por_curso():
        print("  ", r["titulo"], "|", r["alunos"], "alunos |", r["concluidas"], "concluídas | vagas:", r["vagas_restantes"])


while True:
    print("""
===== Aprenda+ =====
1 - Buscar cursos
2 - Matricular aluno
3 - Atualizar progresso
4 - Avaliar curso
5 - Relatórios
6 - Testar validação (preço negativo)
7 - Popular base (seed)
0 - Sair""")
    op = input("Opção: ")
    try:
        if op == "1":
            buscar()
        elif op == "2":
            matricular()
        elif op == "3":
            progresso()
        elif op == "4":
            avaliar()
        elif op == "5":
            mostrar_relatorios()
        elif op == "6":
            testar_preco_negativo(db)
        elif op == "7":
            popular(db)
            print("Base populada!")
        elif op == "0":
            break
        else:
            print("Opção inválida.")
    except (ValueError, IndexError):
        print("Entrada inválida, tente de novo.")
