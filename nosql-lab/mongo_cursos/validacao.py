from pymongo.errors import WriteError
from .conexao import obter_banco

# Regras que o MongoDB confere antes de gravar um curso
regras_cursos = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["titulo", "categoria", "preco", "vagas", "modulos"],
        "properties": {
            "titulo": {"bsonType": "string"},
            "categoria": {"bsonType": "string"},
            "preco": {"bsonType": "number", "minimum": 0},
            "vagas": {"bsonType": "number", "minimum": 0},
            "modulos": {"bsonType": "array"},
        },
    }
}


def preparar_banco(db):
    # cria a coleção com validação (ou atualiza, se já existir)
    if "cursos" in db.list_collection_names():
        db.command("collMod", "cursos", validator=regras_cursos)
    else:
        db.create_collection("cursos", validator=regras_cursos)

    # índices únicos: não deixam repetir título, e-mail ou matrícula
    db.cursos.create_index("titulo", unique=True)
    db.alunos.create_index("email", unique=True)
    db.matriculas.create_index([("aluno_id", 1), ("curso_id", 1)], unique=True)


def testar_preco_negativo(db):
    curso = {
        "titulo": "Curso com preço negativo",
        "categoria": "Teste",
        "preco": -10,
        "vagas": 10,
        "modulos": [],
    }
    try:
        db.cursos.insert_one(curso)
        print("ERRO: o curso foi aceito!")
    except WriteError:
        print("OK: o MongoDB rejeitou o curso com preço negativo.")


if __name__ == "__main__":
    db = obter_banco()
    preparar_banco(db)
    testar_preco_negativo(db)
