from datetime import datetime
from .conexao import obter_banco

db = obter_banco()


def buscar_cursos(categoria=None, preco_max=None, tag=None):
    filtro = {}
    if categoria:
        filtro["categoria"] = categoria
    if preco_max is not None:
        filtro["preco"] = {"$lte": preco_max}
    if tag:
        filtro["tags"] = tag
    # {"modulos": 0} = não traz os módulos
    return list(db.cursos.find(filtro, {"modulos": 0}))


def adicionar_modulo(curso_id, modulo):
    db.cursos.update_one({"_id": curso_id}, {"$push": {"modulos": modulo}})


def matricular_aluno(aluno_id, curso_id):
    """Retorna uma mensagem dizendo o que aconteceu."""
    if db.matriculas.find_one({"aluno_id": aluno_id, "curso_id": curso_id}):
        return "Aluno já está matriculado neste curso."

    # só diminui a vaga se ainda houver vaga (vagas > 0)
    curso = db.cursos.find_one_and_update(
        {"_id": curso_id, "vagas": {"$gt": 0}}, {"$inc": {"vagas": -1}})
    if curso is None:
        return "Curso sem vagas."

    db.matriculas.insert_one({
        "aluno_id": aluno_id,
        "curso_id": curso_id,
        "data": datetime.now(),
        "progresso": 0,
        "concluida": False,
    })
    return "Matrícula realizada!"


def atualizar_progresso(matricula_id, progresso):
    if progresso < 0 or progresso > 100:
        return "Progresso deve estar entre 0 e 100."
    db.matriculas.update_one(
        {"_id": matricula_id},
        {"$set": {"progresso": progresso, "concluida": progresso == 100}})
    return "Progresso atualizado!"


def avaliar_matricula(matricula_id, nota):
    if nota < 1 or nota > 5:
        return "A nota deve ser de 1 a 5."
    res = db.matriculas.update_one(
        {"_id": matricula_id, "concluida": True}, {"$set": {"nota": nota}})
    if res.matched_count == 0:
        return "Só dá para avaliar uma matrícula concluída."
    return "Avaliação registrada!"


def remover_aluno(aluno_id):
    # devolve as vagas dos cursos em que o aluno estava
    for m in db.matriculas.find({"aluno_id": aluno_id}):
        db.cursos.update_one({"_id": m["curso_id"]}, {"$inc": {"vagas": 1}})
    db.matriculas.delete_many({"aluno_id": aluno_id})
    db.alunos.delete_one({"_id": aluno_id})
