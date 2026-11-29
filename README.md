# Aprenda+ · Catálogo em MongoDB

## Como executar

1. Instale as dependências:
   ```bash
   pip install pymongo python-dotenv
   ```
2. Crie um arquivo `.env` na pasta `nosql-lab/` com a conexão do MongoDB Atlas:
   ```
   MONGO_URI=mongodb+srv://USUARIO:SENHA@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
   MONGO_DB=aprendamais
   ```
3. Na pasta `nosql-lab/`, execute:
   ```bash
   python -m mongo_cursos.validacao   # cria a validação e mostra o preço negativo sendo rejeitado
   python -m mongo_cursos.seed        # popula a base (pode rodar mais de uma vez sem duplicar)
   python -m mongo_cursos.main        # abre o menu
   ```

## Modelagem

Foram usadas três coleções: `cursos`, `alunos` e `matriculas`.

**Módulos e instrutor: embutidos no curso.**
- A página do curso mostra título, instrutor e módulos juntos, então uma única leitura traz tudo, sem `joins`.
- Um curso tem poucos módulos (de 3 a 20), com aulas curtas, e eles só existem dentro do curso. O documento fica pequeno, muito abaixo do limite de 16 MB.

**Matrículas: coleção própria, com referências `aluno_id` e `curso_id`.**
- O número de matrículas só cresce, e o progresso muda com frequência. Embutidas no curso, elas poderiam ultrapassar o limite de 16 MB por documento.
- Com a coleção própria, é fácil buscar os cursos de um aluno e garantir, com um índice único em `(aluno_id, curso_id)`, que o aluno não se matricule duas vezes no mesmo curso.

## Pergunta: em que situação embutir as matrículas dentro do documento do curso seria um erro de modelagem?

Seria um erro quando a lista de matrículas cresce sem limite e muda com frequência, como acontece na Aprenda+.

- Um curso popular pode acumular milhares de matrículas, e o documento pode ultrapassar o limite de 16 MB.
- Toda leitura do curso traria matrículas que a página não usa, deixando a consulta mais pesada.
- Cada atualização de progresso ou nota alteraria o documento do curso, concentrando muitas escritas nele.
- Seria difícil listar os cursos de um aluno e impedir matrículas duplicadas.

Embutir só vale para dados pequenos, limitados e lidos junto com o documento principal, como os módulos e o instrutor.
