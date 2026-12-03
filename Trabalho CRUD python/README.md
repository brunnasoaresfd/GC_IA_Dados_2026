# API de Personagens

## Instalar e executar

Instale o [uv](https://docs.astral.sh/uv/) e rode:

```bash
uv sync ### Baixa
uv run uvicorn app:app --reload ### RODA
```

A API fica em `http://127.0.0.1:8000`. O banco SQLite `characters.db` é criado automaticamente e mantém os dados entre reinicializações.

## Documentação

Abra `http://127.0.0.1:8000/docs` para testar as rotas pelo Swagger.

## Endpoints

| Método | Rota | Resultado |
| --- | --- | --- |
| POST | `/personagens` | Cria personagem e retorna 201 |
| GET | `/personagens` | Lista personagens; aceita o filtro opcional `?casa=Stark` |
| GET | `/personagens/{id}` | Busca personagem; retorna 404 se não existir |
| PUT | `/personagens/{id}` | Atualiza personagem; retorna 404 se não existir |
| DELETE | `/personagens/{id}` | Remove personagem; retorna 204 ou 404 |

`nome` e `casa` são obrigatórios. `idade` é opcional e não pode ser negativa. `vivo` é verdadeiro por padrão. Dados inválidos retornam 422.

Exemplo para criar:

```json
{
  "nome": "Arya Stark",
  "casa": "Stark",
  "titulo": "Ninguém",
  "idade": 18,
  "vivo": true
}
```
