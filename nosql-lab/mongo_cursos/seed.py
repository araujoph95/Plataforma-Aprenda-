import random
from datetime import datetime, timedelta
from .conexao import obter_banco
from .validacao import preparar_banco

random.seed(42)  # sempre gera os mesmos dados

categorias = {
    "Dados": ["Python para Dados", "SQL Básico", "Estatística", "Power BI", "Machine Learning", "MongoDB"],
    "Programação": ["Lógica", "JavaScript", "APIs com Python", "Git e GitHub", "Estruturas de Dados", "Docker"],
    "Design": ["Fundamentos de UX", "Figma", "Teoria das Cores", "Tipografia", "Design de Produto", "Prototipação"],
    "Negócios": ["Gestão Ágil", "Finanças Pessoais", "Marketing Digital", "Empreendedorismo", "Liderança", "Métricas"],
    "Idiomas": ["Inglês Técnico", "Espanhol Básico", "Inglês para Entrevistas", "Redação em Inglês", "Conversação", "Francês"],
}
nomes = ["Mariana Alves", "João Pereira", "Beatriz Costa", "Lucas Ferreira", "Camila Ribeiro",
         "Rafael Martins", "Juliana Barbosa", "Pedro Dias", "Larissa Cardoso", "Gustavo Teixeira"]
instrutores = [("Ana Lima", "ana@aprendamais.com"), ("Bruno Souza", "bruno@aprendamais.com"),
               ("Carla Mendes", "carla@aprendamais.com")]


def popular(db):
    preparar_banco(db)

    # --- cursos (30) ---
    for categoria, titulos in categorias.items():
        for titulo in titulos:
            modulos = []
            for i in range(1, random.randint(3, 8) + 1):
                modulos.append({"ordem": i, "titulo": "Módulo %d" % i, "aulas": ["Aula 1", "Aula 2"]})
            nome, email = random.choice(instrutores)
            curso = {
                "titulo": titulo,
                "categoria": categoria,
                "carga_horaria": random.choice([10, 20, 40]),
                "preco": random.choice([0, 99.9, 199.9, 299.9]),
                "vagas": 30,
                "tags": [categoria.lower(), "iniciante"],
                "instrutor": {"nome": nome, "email": email},
                "modulos": modulos,
            }
            # $setOnInsert + upsert: só insere se o título ainda não existir
            db.cursos.update_one({"titulo": titulo}, {"$setOnInsert": curso}, upsert=True)

    # --- alunos (10) ---
    for nome in nomes:
        email = nome.lower().replace(" ", ".") + "@email.com"
        aluno = {"nome": nome, "email": email, "data_cadastro": datetime(2026, 1, 5)}
        db.alunos.update_one({"email": email}, {"$setOnInsert": aluno}, upsert=True)

    # --- matrículas (30) ---
    alunos = list(db.alunos.find())
    cursos = list(db.cursos.find())
    pares = set()
    while len(pares) < 30:
        pares.add((random.randrange(len(alunos)), random.randrange(len(cursos))))

    for a, c in sorted(pares):
        progresso = random.choice([0, 25, 50, 75, 100])
        matricula = {
            "data": datetime(2026, 2, 1) + timedelta(days=random.randint(0, 60)),
            "progresso": progresso,
            "concluida": progresso == 100,
        }
        if progresso == 100:
            matricula["nota"] = random.randint(1, 5)
        filtro = {"aluno_id": alunos[a]["_id"], "curso_id": cursos[c]["_id"]}
        res = db.matriculas.update_one(filtro, {"$setOnInsert": matricula}, upsert=True)
        if res.upserted_id:  # matrícula nova: gasta uma vaga
            db.cursos.update_one({"_id": cursos[c]["_id"]}, {"$inc": {"vagas": -1}})


if __name__ == "__main__":
    db = obter_banco()
    popular(db)
    print("cursos:", db.cursos.count_documents({}))
    print("alunos:", db.alunos.count_documents({}))
    print("matriculas:", db.matriculas.count_documents({}))
