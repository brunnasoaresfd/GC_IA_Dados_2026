from itertools import count

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

FRUITYVICE_URL = "https://www.fruityvice.com/api/fruit"

app = FastAPI(title="API Casa de Suco")
sucos = {}
ids = count(1)


class SucoEntrada(BaseModel):
    nome: str = Field(min_length=1)
    frutas: list[str] = Field(min_length=1)
    tem_gosto_de: str = Field(min_length=1)


async def consultar_fruta(nome: str, cliente: httpx.AsyncClient) -> dict:
    try:
        resposta = await cliente.get(f"{FRUITYVICE_URL}/{nome}")
    except httpx.HTTPError as erro:
        raise HTTPException(status_code=502, detail="Não foi possível consultar a API de frutas.") from erro

    if resposta.status_code == 404:
        raise HTTPException(status_code=404, detail=f"Fruta '{nome}' não encontrada.")
    if resposta.is_error:
        raise HTTPException(status_code=502, detail="Erro ao consultar a API de frutas.")

    fruta = resposta.json()
    return {
        "nome": fruta["name"],
        "calorias": fruta["nutritions"]["calories"],
        "acucar": fruta["nutritions"]["sugar"],
    }


async def montar_suco(dados: SucoEntrada) -> dict:
    async with httpx.AsyncClient(timeout=10) as cliente:
        frutas = [await consultar_fruta(nome, cliente) for nome in dados.frutas]

    return {
        "nome": dados.nome,
        "frutas": [fruta["nome"] for fruta in frutas],
        "tem_gosto_de": dados.tem_gosto_de,
        "total_calorias": round(sum(fruta["calorias"] for fruta in frutas), 1),
        "total_acucar": round(sum(fruta["acucar"] for fruta in frutas), 1),
    }


@app.get("/frutas/{nome}")
async def obter_fruta(nome: str):
    async with httpx.AsyncClient(timeout=10) as cliente:
        return await consultar_fruta(nome, cliente)


@app.post("/sucos", status_code=201)
async def criar_suco(dados: SucoEntrada):
    suco = await montar_suco(dados)
    suco["id"] = next(ids)
    sucos[suco["id"]] = suco
    return suco


@app.get("/sucos")
async def listar_sucos():
    return list(sucos.values())


@app.put("/sucos/{id}")
async def atualizar_suco(id: int, dados: SucoEntrada):
    if id not in sucos:
        raise HTTPException(status_code=404, detail="Suco não encontrado.")

    suco = await montar_suco(dados)
    suco["id"] = id
    sucos[id] = suco
    return suco
