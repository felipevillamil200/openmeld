"""Base común para proveedores que hablan con una CLI de suscripción."""
from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
from typing import ClassVar

from pydantic import BaseModel, ValidationError

from .. import sesiones

TIMEOUT_LLAMADA = int(os.getenv("OPENFORGE_CLI_TIMEOUT", "120"))
_CUPO = asyncio.Semaphore(int(os.getenv("OPENFORGE_CLI_CONCURRENCIA", "1")))
_LOGINS: dict[tuple[str, str], object] = {}


def instruccion_esquema(schema: type[BaseModel]) -> str:
    return ("\n\nResponde SOLO con un objeto JSON válido que cumpla este esquema JSON:\n"
            + json.dumps(schema.model_json_schema(), ensure_ascii=False))


def _limpiar_ansi(texto: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", texto)


class ProveedorCLI:
    ID: ClassVar[str] = ""
    NOMBRE: ClassVar[str] = ""
    RIESGO: ClassVar[str] = "medio"  # bajo | medio | alto
    AVISO: ClassVar[str] = ""
    BIN: ClassVar[str] = ""
    CMD_LOGIN: ClassVar[list[str]] = []
    CMD_ESTADO: ClassVar[list[str]] = []
    CMD_LOGOUT: ClassVar[list[str]] = []
    PIDE_CODIGO: ClassVar[bool] = False
    RE_URL = re.compile(r"https://[^\s\"'<>]+")
    RE_CODIGO = re.compile(r"\b[A-Z0-9]{4,5}-[A-Z0-9]{4,6}\b")

    def disponible(self) -> bool:
        return bool(self.BIN and shutil.which(self.BIN))

    def entorno(self, sid: str) -> dict:
        return sesiones.entorno(sid, self.ID)

    async def iniciar(self, sid: str) -> dict:
        if not self.disponible():
            raise RuntimeError(f"{self.NOMBRE}: la CLI no está instalada en este servidor")
        if sesiones.contar_sesiones() >= sesiones.MAX_SESIONES and not (sesiones.RAIZ / sesiones.validar_id(sid)).exists():
            raise RuntimeError("hay demasiadas sesiones activas; espera un momento")

        try:
            import pexpect
        except ImportError as exc:
            raise RuntimeError("falta pexpect en el servidor") from exc

        self._matar_login(sid)
        sesiones.home(sid, self.ID)
        env = self.entorno(sid)
        hijo = pexpect.spawn(
            self.CMD_LOGIN[0],
            self.CMD_LOGIN[1:],
            env=env,
            cwd=str(sesiones.home(sid, self.ID)),
            encoding="utf-8",
            codec_errors="replace",
            timeout=5,
            dimensions=(24, 200),
        )
        _LOGINS[(sid, self.ID)] = hijo
        buf, url, codigo = "", None, None
        for _ in range(45):
            try:
                trozo = hijo.read_nonblocking(size=4096, timeout=1)
                if trozo:
                    buf += trozo
            except pexpect.TIMEOUT:
                pass
            except pexpect.EOF:
                break
            limpio = _limpiar_ansi(buf)
            if url is None:
                m = self.RE_URL.search(limpio)
                if m:
                    url = m.group(0).rstrip(".,);]")
            if codigo is None:
                m = self.RE_CODIGO.search(limpio)
                if m:
                    codigo = m.group(0)
            if url and (codigo or not self.PIDE_CODIGO):
                break
            if url and self.PIDE_CODIGO:
                break
        if not url:
            self._matar_login(sid)
            raise RuntimeError(f"{self.NOMBRE}: la CLI no mostró el link de login (¿falta TTY o el binario falló?)")
        sesiones.tocar(sid, self.ID)
        return {"url": url, "codigo": codigo, "pide_codigo": self.PIDE_CODIGO}

    async def enviar_codigo(self, sid: str, codigo: str) -> None:
        hijo = _LOGINS.get((sid, self.ID))
        if hijo is None:
            raise RuntimeError("no hay un login en curso; inicia de nuevo")
        hijo.sendline(codigo.strip())  # type: ignore[attr-defined]

    async def conectado(self, sid: str) -> bool:
        if not self.disponible():
            return False
        if await self._hay_credenciales(sid):
            sesiones.tocar(sid, self.ID)
            self._matar_login(sid)
            return True
        return False

    async def _hay_credenciales(self, sid: str) -> bool:
        if not self.CMD_ESTADO:
            return False
        p = await asyncio.create_subprocess_exec(
            *self.CMD_ESTADO,
            env=self.entorno(sid),
            cwd=str(sesiones.home(sid, self.ID)),
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        try:
            return await asyncio.wait_for(p.wait(), 20) == 0
        except asyncio.TimeoutError:
            p.kill()
            return False

    async def desconectar(self, sid: str) -> None:
        self._matar_login(sid)
        if self.CMD_LOGOUT and self.disponible():
            p = await asyncio.create_subprocess_exec(
                *self.CMD_LOGOUT,
                env=self.entorno(sid),
                cwd=str(sesiones.home(sid, self.ID)),
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            try:
                await asyncio.wait_for(p.wait(), 15)
            except asyncio.TimeoutError:
                p.kill()
        sesiones.borrar(sid, self.ID)

    def comando(self, system: str, prompt: str, schema: type[BaseModel], max_tokens: int) -> tuple[list[str], str | None]:
        raise NotImplementedError

    def extraer(self, salida: str, schema: type[BaseModel]) -> tuple[BaseModel, int, int]:
        raise NotImplementedError

    async def estructurado(self, sid: str, system: str, prompt: str, schema: type[BaseModel], max_tokens: int):
        if not await self.conectado(sid):
            raise RuntimeError(f"{self.NOMBRE}: no hay sesión conectada")
        argv, stdin = self.comando(system, prompt, schema, max_tokens)
        async with _CUPO:
            p = await asyncio.create_subprocess_exec(
                *argv,
                env=self.entorno(sid),
                cwd=str(sesiones.home(sid, self.ID)),
                stdin=asyncio.subprocess.PIPE if stdin is not None else asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            try:
                out, _err = await asyncio.wait_for(
                    p.communicate(stdin.encode("utf-8") if stdin is not None else None),
                    TIMEOUT_LLAMADA,
                )
            except asyncio.TimeoutError:
                p.kill()
                raise RuntimeError(f"{self.NOMBRE}: tiempo agotado") from None
        if p.returncode != 0:
            raise RuntimeError(f"{self.NOMBRE}: la CLI falló (código {p.returncode})")
        try:
            return self.extraer(out.decode("utf-8", "replace"), schema)
        except (ValidationError, ValueError, KeyError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"{self.NOMBRE}: respuesta no cumple el esquema") from exc

    def _matar_login(self, sid: str) -> None:
        hijo = _LOGINS.pop((sid, self.ID), None)
        if hijo is None:
            return
        try:
            hijo.close(force=True)  # type: ignore[attr-defined]
        except Exception:  # noqa: BLE001
            pass
