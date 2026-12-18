import json
from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
DB_FILE = Path("keys_db.json")


def carregar_db() -> dict:
    if DB_FILE.exists():
        return json.loads(DB_FILE.read_text(encoding="utf-8"))
    return {}


def salvar_db(dados: dict) -> None:
    DB_FILE.write_text(json.dumps(dados, indent=2, ensure_ascii=False), encoding="utf-8")


class AuthReq(BaseModel):
    key: str
    hwid: str


@app.post("/api/auth-key")
def auth_key(req: AuthReq):
    key = req.key.strip().upper()
    hwid = req.hwid.strip().upper()
    db = carregar_db()

    registro = db.get(key)
    if not registro or not registro.get("ativa", False):
        return {"ok": False, "motivo": "Key invalida ou desativada."}

    hwid_salvo = registro.get("hwid")
    if hwid_salvo is None:
        registro["hwid"] = hwid
        salvar_db(db)
        return {"ok": True, "motivo": "Key vinculada ao HWID."}

    if hwid_salvo != hwid:
        return {"ok": False, "motivo": "Key ja vinculada a outro PC."}

    return {"ok": True, "motivo": "Acesso liberado."}