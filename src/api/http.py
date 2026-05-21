import asyncio
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware


class HTTPServer:
    def __init__(
        self,
        config: Any,
        db: Any,
        relay_agent: Any = None,
        vault: Any = None,
        identity: Any = None,
        guide_orchestrator: Any = None,
    ) -> None:
        self._config = config
        self._db = db
        self._relay_agent = relay_agent
        self._vault = vault
        self._identity = identity
        self._guide_orchestrator = guide_orchestrator
        self._app = FastAPI(title="THE ALPHA API", version="2.0.0")
        self._server: Any = None
        self._setup_routes()
        self._setup_middleware()

    def _setup_middleware(self) -> None:
        self._app.add_middleware(
            CORSMiddleware,
            allow_origins=self._config.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    def _setup_routes(self) -> None:
        @self._app.get("/health")
        async def health() -> dict[str, Any]:
            return {"status": "ok", "version": "2.0.0"}

        @self._app.get("/api/state")
        async def get_state() -> dict[str, Any]:
            if self._relay_agent:
                state = await self._relay_agent.get_state()
                return state  # type: ignore[no-any-return]
            return {"running": False}

        @self._app.post("/api/command")
        async def post_command(data: dict[str, Any]) -> dict[str, Any]:
            text = data.get("text", "")
            if not text:
                raise HTTPException(status_code=400, detail="No text provided")
            if self._relay_agent:
                result = await self._relay_agent.process_command(text)
                return result  # type: ignore[no-any-return]
            raise HTTPException(status_code=503, detail="Relay agent not available")

        @self._app.get("/api/sessions")
        async def list_sessions(limit: int = 20) -> dict[str, Any]:
            sessions = await self._db.fetchall(
                "SELECT * FROM relay_sessions ORDER BY started_at DESC LIMIT ?",
                (limit,),
            )
            return {"sessions": sessions}

        @self._app.get("/api/sessions/{session_id}")
        async def get_session(session_id: str) -> dict[str, Any]:
            session = await self._db.fetchone(
                "SELECT * FROM relay_sessions WHERE session_id=?",
                (session_id,),
            )
            if not session:
                raise HTTPException(status_code=404, detail="Session not found")
            sql = (
                "SELECT id, role, created_at, tokens, model, latency_ms "
                "FROM relay_messages WHERE session_id=? ORDER BY id"
            )
            messages = await self._db.fetchall(sql, (session_id,))
            return {"session": session, "messages": messages}

        @self._app.get("/api/metrics")
        async def get_metrics() -> dict[str, Any]:
            from src.utils.metrics import get_metrics

            return get_metrics().all_stats()

        @self._app.get("/api/health-score")
        async def health_score() -> dict[str, Any]:
            from src.utils.metrics import get_metrics

            m = get_metrics()
            raw = m.all_stats()

            llm_keys = [k for k in raw if "llm" in k.lower() or "generate" in k.lower()]
            voice_keys = [
                k for k in raw if "voice" in k.lower() or "stt" in k.lower() or "tts" in k.lower()
            ]
            auto_keys = [k for k in raw if "auto" in k.lower() or "exec" in k.lower()]

            def _service_score(keys: list[str]) -> float:
                scores: list[float] = []
                for k in keys:
                    s = raw[k]
                    if s["count"] == 0:
                        continue
                    err_rate = s["error_rate"]
                    latency_ok = (
                        1.0 if s["avg_ms"] < 5000 else max(0.0, 1.0 - (s["avg_ms"] - 5000) / 20000)
                    )
                    reliability = 1.0 - err_rate
                    scores.append((reliability * 0.7 + latency_ok * 0.3) * 100)
                return round(sum(scores) / max(len(scores), 1), 1)

            llm_score = _service_score(llm_keys)
            voice_score = _service_score(voice_keys)
            auto_score = _service_score(auto_keys)
            overall = (
                round((llm_score + voice_score + auto_score) / 3, 1)
                if any([llm_score, voice_score, auto_score])
                else 100.0
            )

            return {
                "overall": overall,
                "llm": llm_score,
                "voice": voice_score,
                "automation": auto_score,
                "services": {
                    k: {"avg_ms": v["avg_ms"], "error_rate": v["error_rate"], "count": v["count"]}
                    for k, v in raw.items()
                },
                "status": "healthy"
                if overall >= 70
                else ("degraded" if overall >= 40 else "critical"),
            }

        @self._app.get("/api/config")
        async def get_config() -> dict[str, Any]:
            return self._config.model_dump()  # type: ignore[no-any-return]

        @self._app.get("/api/guide/state")
        async def guide_state() -> dict[str, Any]:
            if not self._guide_orchestrator:
                raise HTTPException(status_code=503, detail="Guide not available")
            return self._guide_orchestrator.get_progress()  # type: ignore[no-any-return]

        @self._app.post("/api/guide/start")
        async def guide_start(data: dict[str, Any]) -> dict[str, Any]:
            if not self._guide_orchestrator:
                raise HTTPException(status_code=503, detail="Guide not available")
            app_name = data.get("app_name", "")
            task = data.get("task", "")
            success = await self._guide_orchestrator.start_guide(app_name, task)
            if not success:
                raise HTTPException(status_code=404, detail=f"No guide found for {app_name}/{task}")
            return self._guide_orchestrator.get_progress()  # type: ignore[no-any-return]

        @self._app.post("/api/guide/next")
        async def guide_next() -> dict[str, Any]:
            if not self._guide_orchestrator:
                raise HTTPException(status_code=503, detail="Guide not available")
            result = await self._guide_orchestrator.next_step()
            if result is None:
                return {
                    "success": True,
                    "finished": True,
                    **self._guide_orchestrator.get_progress(),
                }
            return {
                "success": True,
                "finished": False,
                **result,
                **self._guide_orchestrator.get_progress(),
            }

        @self._app.post("/api/guide/prev")
        async def guide_prev() -> dict[str, Any]:
            if not self._guide_orchestrator:
                raise HTTPException(status_code=503, detail="Guide not available")
            result = await self._guide_orchestrator.previous_step()
            if result is None:
                return {
                    "success": True,
                    "at_start": True,
                    **self._guide_orchestrator.get_progress(),
                }
            return {
                "success": True,
                "at_start": False,
                **result,
                **self._guide_orchestrator.get_progress(),
            }

        @self._app.post("/api/guide/stop")
        async def guide_stop() -> dict[str, Any]:
            if self._guide_orchestrator:
                self._guide_orchestrator.hide()
            return {"success": True}

    async def start(self) -> None:
        try:
            config = uvicorn.Config(
                self._app,
                host="127.0.0.1",
                port=self._config.http_port,
                log_level="info",
            )
            self._server = uvicorn.Server(config)
            await self._server.serve()
        except (OSError, SystemExit):
            import logging

            logging.warning(f"Port {self._config.http_port} in use, HTTP server not started")

    async def stop(self) -> None:
        if self._server:
            try:
                self._server.should_exit = True
                await asyncio.sleep(0.1)
            except Exception:
                pass
