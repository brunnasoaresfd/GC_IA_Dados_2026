from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select
 
class CharacterData(SQLModel): # Como o banco espera receber os dados
    nome: str
    casa: str
    titulo: str | None = None
    idade: int | None = Field(default=None, ge=0)
    vivo: bool = True


class Character(CharacterData, table=True):  # Adicionando uma chave priumaria a cada personagem criado
    id: int | None = Field(default=None, primary_key=True)


database_path = Path(__file__).with_name("characters.db") # Criando o banco de dados
engine = create_engine(f"sqlite:///{database_path}")


@asynccontextmanager
async def lifespan(app: FastAPI): 
    SQLModel.metadata.create_all(engine)
    yield

app = FastAPI(title="API de Personagens", lifespan=lifespan) # Criando a API 

@app.post("/personagens", response_model=Character, status_code=201) # 201 é sucesso 
def create_character(data: CharacterData):
    character = Character.model_validate(data)
    with Session(engine) as session:
        session.add(character) #Peguei as caracteres
        session.commit() #Enviei para o banco de dados
        session.refresh(character) # Atualizei o banco
        return character


@app.get("/personagens", response_model=list[Character]) # Ta pegando os personagens de acordo com a casa(Sobrenome)
def list_characters(casa: str | None = Query(default=None)):
    with Session(engine) as session:
        statement = select(Character)
        if casa:
            statement = statement.where(Character.casa == casa)
        return session.exec(statement).all()


@app.get("/personagens/{character_id}", response_model=Character) # Ta pegando o personagem de acordo com o ID
def get_character(character_id: int):
    with Session(engine) as session:
        character = session.get(Character, character_id)
        if character is None:
            raise HTTPException(status_code=404, detail="Personagem não encontrado")
        return character


@app.put("/personagens/{character_id}", response_model=Character) # Ta atualizando o personagem de acordo com o ID
def update_character(character_id: int, data: CharacterData):
    with Session(engine) as session:
        character = session.get(Character, character_id)
        if character is None:
            raise HTTPException(status_code=404, detail="Personagem não encontrado")
        character.sqlmodel_update(data.model_dump())
        session.add(character)
        session.commit()
        session.refresh(character)
        return character


@app.delete("/personagens/{character_id}", status_code=204)
def delete_character(character_id: int):
    with Session(engine) as session:
        character = session.get(Character, character_id)
        if character is None:
            raise HTTPException(status_code=404, detail="Personagem não encontrado")
        session.delete(character)
        session.commit()
