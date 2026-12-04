# API Casa de Suco

API em Python com FastAPI que consulta os dados nutricionais na Fruityvice e permite cadastrar, listar e atualizar sucos.

## Executar

```bash
uv sync
uv run uvicorn app:app --reload
```

A documentação interativa fica em `http://127.0.0.1:8000/docs`.

## Rotas

- `GET /frutas/{nome}` consulta nome, calorias e açúcar de uma fruta.
- `POST /sucos` cadastra um suco e calcula os totais considerando 100 g de cada fruta.
- `GET /sucos` lista os sucos cadastrados.
- `PUT /sucos/{id}` atualiza um suco e recalcula os totais.

Exemplo de corpo para cadastro ou atualização:

```json
{
  "nome": "Vitamina Tropical",
  "frutas": ["banana", "strawberry"],
  "tem_gosto_de": "Tamarindo"
}
```

Os sucos ficam armazenados em memória e são apagados quando a aplicação é reiniciada.
