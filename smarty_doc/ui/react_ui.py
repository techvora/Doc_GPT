"""React UI service for serving the frontend and handling WebSocket connections."""

import json
import logging
import asyncio
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from injector import inject, singleton
from llama_index.core.llms import ChatMessage, ChatResponse, MessageRole
from llama_index.core.types import TokenGen

from smarty_doc.core.constants import PROJECT_ROOT_PATH
from smarty_doc.open_ai.extensions.context_filter import ContextFilter
from smarty_doc.modes.chat_mode.chat_service import ChatService, CompletionGen
from smarty_doc.modes.search_mode.chunks_service import Chunk, ChunksService
from smarty_doc.modes.rag_mode.ingest_service import IngestService
from smarty_doc.modes.summarize_mode.summarize_service import SummarizeService
from smarty_doc.core.settings import settings

logger = logging.getLogger(__name__)

FRONTEND_BUILD_PATH = PROJECT_ROOT_PATH.parent / "frontend" / "public"


class Source:
    def __init__(self, file: str, page: str, text: str):
        self.file = file
        self.page = page
        self.text = text

    @staticmethod
    def curate_sources(sources: List[Chunk]) -> List["Source"]:
        curated_sources = []
        for chunk in sources:
            doc_metadata = chunk.document.doc_metadata
            file_name = doc_metadata.get("file_name", "-") if doc_metadata else "-"
            page_label = doc_metadata.get("page_label", "-") if doc_metadata else "-"
            source = Source(file=file_name, page=page_label, text=chunk.text)
            curated_sources.append(source)
            curated_sources = list(dict.fromkeys(curated_sources).keys())  # Unique sources only
        return curated_sources


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        try:
            await websocket.send_text(message)
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            self.disconnect(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting message: {e}")
                self.disconnect(connection)


@singleton
class ReactUIService:
    @inject
    def __init__(
        self,
        ingest_service: IngestService,
        chat_service: ChatService,
        chunks_service: ChunksService,
        summarize_service: SummarizeService,
    ) -> None:
        self._ingest_service = ingest_service
        self._chat_service = chat_service
        self._chunks_service = chunks_service
        self._summarize_service = summarize_service
        self.manager = ConnectionManager()

    async def handle_websocket(self, websocket: WebSocket):
        await self.manager.connect(websocket)
        try:
            while True:
                data = await websocket.receive_text()
                message_data = json.loads(data)
                await self._process_message(websocket, message_data)
        except WebSocketDisconnect:
            self.manager.disconnect(websocket)
        except Exception as e:
            logger.error(f"WebSocket error: {e}")
            self.manager.disconnect(websocket)

    async def _process_message(self, websocket: WebSocket, message_data: Dict[str, Any]):
        try:
            message = message_data.get("message", "")
            mode = message_data.get("mode", "RAG")
            selected_file = message_data.get("selectedFile")
            system_prompt = message_data.get("systemPrompt", "")
            
            logger.info(f"Processing message: {message}, mode: {mode}")

            # Build history from previous messages if needed
            history_messages = []
            if system_prompt:
                history_messages.append(
                    ChatMessage(content=system_prompt, role=MessageRole.SYSTEM)
                )

            new_message = ChatMessage(content=message, role=MessageRole.USER)
            all_messages = [*history_messages, new_message]

            # Process based on mode
            if mode == "RAG":
                await self._handle_rag_mode(websocket, all_messages, selected_file)
            elif mode == "Search":
                await self._handle_search_mode(websocket, message, selected_file)
            elif mode == "Basic":
                await self._handle_basic_mode(websocket, all_messages)
            elif mode == "Summarize":
                await self._handle_summarize_mode(websocket, message, selected_file)
            else:
                await self._send_error(websocket, f"Unknown mode: {mode}")

        except Exception as e:
            logger.error(f"Error processing message: {e}")
            await self._send_error(websocket, f"Error processing message: {str(e)}")

    async def _handle_rag_mode(self, websocket: WebSocket, messages: List[ChatMessage], selected_file: Optional[str]):
        try:
            # Check if we have any files available for context
            ingested_files = self._ingest_service.list_ingested()
            if not ingested_files:
                await self._send_message(websocket, "No files have been uploaded yet. Please upload some documents first to use RAG mode, or switch to Basic mode for general chat.")
                return

            context_filter = None
            if selected_file:
                docs_ids = []
                for ingested_document in ingested_files:
                    if (
                        ingested_document.doc_metadata
                        and ingested_document.doc_metadata["file_name"] == selected_file
                    ):
                        docs_ids.append(ingested_document.doc_id)
                context_filter = ContextFilter(docs_ids=docs_ids)

            query_stream = self._chat_service.stream_chat(
                messages=messages,
                use_context=True,
                context_filter=context_filter,
            )

            full_response = ""
            sources = []
            logger.info(f"RAG Stream type: {type(query_stream.response)}")
            
            # Collect the full response first
            full_response = ""
            if hasattr(query_stream.response, '__iter__'):
                for delta in query_stream.response:
                    if isinstance(delta, str):
                        full_response += str(delta)
                    elif isinstance(delta, ChatResponse):
                        full_response += delta.delta or ""
            else:
                full_response = str(query_stream.response)
            
            # Check for empty response and provide helpful message
            if full_response.strip() == "Empty Response":
                await self._send_message(websocket, "I couldn't find relevant information in the uploaded documents to answer your question. Try rephrasing your question or upload more relevant documents.")
                return
            
            # Send the complete response at once
            await self._send_message(websocket, full_response)

            if query_stream.sources:
                sources = Source.curate_sources(query_stream.sources)
                await self._send_sources(websocket, sources)

        except Exception as e:
            logger.error(f"Error in RAG mode: {e}")
            await self._send_error(websocket, f"Error in RAG mode: {str(e)}")

    async def _handle_search_mode(self, websocket: WebSocket, message: str, selected_file: Optional[str] = None):  # noqa: ARG002
        try:
            response = self._chunks_service.retrieve_relevant(
                text=message, limit=4, prev_next_chunks=0
            )
            sources = Source.curate_sources(response)
            
            search_results = "\n\n\n".join(
                f"{index}. **{source.file} (page {source.page})**\n {source.text}"
                for index, source in enumerate(sources, start=1)
            )
            
            await self._send_message(websocket, search_results)
            await self._send_sources(websocket, sources)

        except Exception as e:
            logger.error(f"Error in search mode: {e}")
            await self._send_error(websocket, f"Error in search mode: {str(e)}")

    async def _handle_basic_mode(self, websocket: WebSocket, messages: List[ChatMessage]):
        try:
            llm_stream = self._chat_service.stream_chat(
                messages=messages,
                use_context=False,
            )

            # Collect the full response first
            full_response = ""
            if hasattr(llm_stream.response, '__iter__'):
                for delta in llm_stream.response:
                    if isinstance(delta, str):
                        full_response += str(delta)
                    elif isinstance(delta, ChatResponse):
                        full_response += delta.delta or ""
            else:
                full_response = str(llm_stream.response)
            
            # Send the complete response at once
            await self._send_message(websocket, full_response)

        except Exception as e:
            logger.error(f"Error in basic mode: {e}")
            await self._send_error(websocket, f"Error in basic mode: {str(e)}")

    async def _handle_summarize_mode(self, websocket: WebSocket, message: str, selected_file: Optional[str]):
        try:
            context_filter = None
            if selected_file:
                docs_ids = []
                for ingested_document in self._ingest_service.list_ingested():
                    if (
                        ingested_document.doc_metadata
                        and ingested_document.doc_metadata["file_name"] == selected_file
                    ):
                        docs_ids.append(ingested_document.doc_id)
                context_filter = ContextFilter(docs_ids=docs_ids)

            summary_stream = self._summarize_service.stream_summarize(
                use_context=True,
                context_filter=context_filter,
                instructions=message,
            )

            full_response = ""
            for token in summary_stream:
                full_response += str(token)
                await self._send_message_chunk(websocket, full_response)

        except Exception as e:
            logger.error(f"Error in summarize mode: {e}")
            await self._send_error(websocket, f"Error in summarize mode: {str(e)}")

    async def _send_message(self, websocket: WebSocket, content: str):
        message = {
            "type": "message",
            "content": content
        }
        await self.manager.send_personal_message(json.dumps(message), websocket)

    async def _send_message_chunk(self, websocket: WebSocket, content: str):
        # This method is intentionally similar to _send_message but used for streaming
        # It could be refactored to share code, but keeping separate for clarity
        message = {
            "type": "message",
            "content": content
        }
        await self.manager.send_personal_message(json.dumps(message), websocket)

    async def _send_sources(self, websocket: WebSocket, sources: List[Source]):
        sources_data = [
            {
                "file": source.file,
                "page": source.page,
                "text": source.text
            }
            for source in sources
        ]
        message = {
            "type": "sources",
            "sources": sources_data
        }
        await self.manager.send_personal_message(json.dumps(message), websocket)

    async def _send_error(self, websocket: WebSocket, error: str):
        message = {
            "type": "error",
            "error": error
        }
        await self.manager.send_personal_message(json.dumps(message), websocket)

    def mount_in_app(self, app: FastAPI, path: str) -> None:
        """Mount the React UI and WebSocket endpoints."""
        logger.info("Mounting React UI at path=%s", path)
        
        # Serve static files from frontend public directory
        if FRONTEND_BUILD_PATH.exists():
            # Serve the Smarty UI HTML file
            @app.get(f"{path}")
            async def serve_smarty_ui():
                return FileResponse(FRONTEND_BUILD_PATH / "smarty-ui.html")
            
            @app.get(f"{path}/")
            async def serve_smarty_ui_root():
                return FileResponse(FRONTEND_BUILD_PATH / "smarty-ui.html")
        else:
            logger.warning("Frontend directory not found at %s.", FRONTEND_BUILD_PATH)
            
            @app.get(f"{path}")
            async def serve_placeholder():
                return {"message": "Frontend not found. Please check the frontend directory."}

        # WebSocket endpoint - add directly to the main app
        # We need to bypass the dependency injection for WebSocket
        from fastapi.routing import APIRoute
        from starlette.routing import WebSocketRoute
        
        # Create a WebSocket route that bypasses dependencies
        websocket_route = WebSocketRoute("/ws", self.handle_websocket)
        app.router.routes.append(websocket_route)
