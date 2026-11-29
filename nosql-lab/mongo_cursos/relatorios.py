from .conexao import obter_banco

db = obter_banco()


def receita_por_categoria():
    """Quantas matrículas e quanto de receita cada categoria gerou."""
    return list(db.matriculas.aggregate([
        {"$lookup": {"from": "cursos", "localField": "curso_id",
                     "foreignField": "_id", "as": "curso"}},
        {"$unwind": "$curso"},
        {"$group": {"_id": "$curso.categoria",
                    "matriculas": {"$sum": 1},
                    "receita": {"$sum": "$curso.preco"}}},
        {"$sort": {"receita": -1}},
    ]))


def ranking_notas():
    """Cursos com maior nota média."""
    return list(db.matriculas.aggregate([
        {"$match": {"nota": {"$exists": True}}},
        {"$group": {"_id": "$curso_id",
                    "media": {"$avg": "$nota"},
                    "avaliacoes": {"$sum": 1}}},
        {"$lookup": {"from": "cursos", "localField": "_id",
                     "foreignField": "_id", "as": "curso"}},
        {"$unwind": "$curso"},
        {"$project": {"_id": 0, "titulo": "$curso.titulo",
                      "media": 1, "avaliacoes": 1}},
        {"$sort": {"media": -1}},
        {"$limit": 10},
    ]))


def alunos_por_curso():
    """Quantos alunos e quantas conclusões cada curso tem."""
    return list(db.matriculas.aggregate([
        {"$group": {"_id": "$curso_id",
                    "alunos": {"$sum": 1},
                    "concluidas": {"$sum": {"$cond": ["$concluida", 1, 0]}}}},
        {"$lookup": {"from": "cursos", "localField": "_id",
                     "foreignField": "_id", "as": "curso"}},
        {"$unwind": "$curso"},
        {"$project": {"_id": 0, "titulo": "$curso.titulo",
                      "alunos": 1, "concluidas": 1,
                      "vagas_restantes": "$curso.vagas"}},
        {"$sort": {"alunos": -1}},
    ]))
