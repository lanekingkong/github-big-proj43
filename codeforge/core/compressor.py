"""
ForgeSqueeze - Intelligent Context Compression Engine

Inspired by Headroom (headroomlabs-ai). Reduces token consumption by 60-95%
through content-aware compression routing. Handles JSON, code, prose, and
logs with specialized compressors. Supports reversible compression (CCR)
with on-demand retrieval.

Architecture:
    Content → ContentRouter → SmartCrusher / CodeCompressor / ProseCompressor
         → Compressed output + Cache for retrieval
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional

from codeforge.core.config import CompressorConfig


logger = logging.getLogger(__name__)


class ContentType(str, Enum):
    """Detected content types for routing to appropriate compressor."""

    JSON = "json"
    CODE = "code"
    PROSE = "prose"
    LOG = "log"
    MIXED = "mixed"
    AUTO = "auto"


@dataclass
class CompressionResult:
    """Result of a compression operation."""

    original_text: str
    compressed_text: str
    original_tokens: int
    compressed_tokens: int
    compression_ratio: float
    content_type: ContentType
    compression_time_ms: float
    cache_key: str = ""
    reversible: bool = True

    @property
    def savings_percent(self) -> float:
        return round((1 - self.compression_ratio) * 100, 1)


class LRUCache:
    """Simple LRU cache for compression results."""

    def __init__(self, max_entries: int = 10000) -> None:
        self._cache: OrderedDict[str, CompressionResult] = OrderedDict()
        self.max_entries = max_entries

    def get(self, key: str) -> Optional[CompressionResult]:
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        return None

    def put(self, key: str, value: CompressionResult) -> None:
        if key in self._cache:
            self._cache.move_to_end(key)
        else:
            if len(self._cache) >= self.max_entries:
                self._cache.popitem(last=False)
        self._cache[key] = value

    def clear(self) -> None:
        self._cache.clear()


class ContentRouter:
    """Detects content type and routes to appropriate compressor."""

    JSON_INDICATORS = ['{', '[', '":', '": ', '{"']
    CODE_INDICATORS = ['def ', 'class ', 'function ', 'import ', 'const ', 'let ',
                       'var ', 'fn ', 'func ', 'public class', 'package ']
    LOG_INDICATORS = ['ERROR', 'WARN', 'INFO', 'DEBUG', 'TRACE', 'Exception',
                      'Stack trace', 'at ', 'thread', 'pid=']

    @classmethod
    def detect(cls, text: str) -> ContentType:
        """Auto-detect the content type of the given text."""
        if not text.strip():
            return ContentType.PROSE

        lines = text.strip().split("\n")[:20]
        sample = "\n".join(lines)

        json_count = sum(1 for indicator in cls.JSON_INDICATORS if indicator in sample)
        code_count = sum(1 for indicator in cls.CODE_INDICATORS if indicator in sample)
        log_count = sum(1 for indicator in cls.LOG_INDICATORS if indicator in sample)

        if json_count >= 2:
            return ContentType.JSON
        if code_count >= 2:
            return ContentType.CODE
        if log_count >= 2:
            return ContentType.LOG
        return ContentType.PROSE


class SmartCrusher:
    """JSON-specific compressor. Strips formatting, redundant fields, whitespace."""

    REDUNDANT_KEYS = {"_id", "__v", "createdAt", "updatedAt", "timestamp", "metadata"}
    MAX_ARRAY_ITEMS = 5

    @classmethod
    def compress(cls, text: str) -> tuple[str, str]:
        """Compress JSON content. Returns (compressed, cache_key)."""
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return cls._fallback_compress(text)

        compressed = cls._compress_value(data)
        cache_key = hashlib.sha256(text.encode()).hexdigest()[:16]
        return json.dumps(compressed, separators=(",", ":")), cache_key

    @classmethod
    def _compress_value(cls, value: Any, depth: int = 0) -> Any:
        if depth > 5:
            return "..."
        if isinstance(value, dict):
            result = {}
            for k, v in value.items():
                if k in cls.REDUNDANT_KEYS:
                    continue
                result[k] = cls._compress_value(v, depth + 1)
            return result
        if isinstance(value, list):
            if len(value) > cls.MAX_ARRAY_ITEMS:
                return [cls._compress_value(v, depth + 1) for v in value[:cls.MAX_ARRAY_ITEMS]] + [f"... ({len(value) - cls.MAX_ARRAY_ITEMS} more)"]
            return [cls._compress_value(v, depth + 1) for v in value]
        if isinstance(value, str) and len(value) > 200:
            return value[:200] + "..."
        return value

    @classmethod
    def _fallback_compress(cls, text: str) -> tuple[str, str]:
        cache_key = hashlib.sha256(text.encode()).hexdigest()[:16]
        lines = text.split("\n")
        compressed = "\n".join(line.rstrip() for line in lines)
        return compressed, cache_key


class CodeCompressor:
    """Code-specific compressor. Strips comments, empty lines, verbose signatures."""

    @classmethod
    def compress(cls, text: str, preserve_docstrings: bool = True) -> tuple[str, str]:
        """Compress code content."""
        cache_key = hashlib.sha256(text.encode()).hexdigest()[:16]
        lines = text.split("\n")
        result_lines = []
        in_multiline_comment = False

        for line in lines:
            stripped = line.strip()

            # Skip blank lines
            if not stripped:
                continue

            # Handle multiline comments
            if '"""' in stripped or "'''" in stripped:
                if preserve_docstrings:
                    result_lines.append(line)
                    continue
                count = stripped.count('"""') + stripped.count("'''")
                if count % 2 == 1:
                    in_multiline_comment = not in_multiline_comment
                continue

            if in_multiline_comment:
                continue

            # Skip single-line comments
            if stripped.startswith("#") or stripped.startswith("//"):
                continue

            # Skip verbose logging lines
            if re.match(r'^\s*(log|logger|console)\.(debug|info|trace)', stripped):
                continue

            result_lines.append(line)

        compressed = "\n".join(result_lines)
        return compressed, cache_key


class ProseCompressor:
    """Prose/natural language compressor. Sentence-level compression."""

    @classmethod
    def compress(cls, text: str) -> tuple[str, str]:
        """Compress prose content by removing redundant sentences."""
        cache_key = hashlib.sha256(text.encode()).hexdigest()[:16]
        sentences = re.split(r'(?<=[.!?])\s+', text)

        if len(sentences) <= 3:
            return text, cache_key

        # Keep first 2 sentences, every 3rd sentence of the middle, and last sentence
        if len(sentences) <= 5:
            compressed = " ".join(sentences)
        else:
            kept = [sentences[0], sentences[1]]
            middle = sentences[2:-1]
            kept.extend(middle[::3])
            kept.append(sentences[-1])
            compressed = " ".join(kept)

        return compressed, cache_key


class LogCompressor:
    """Log-specific compressor. Deduplicates repeated patterns, strips timestamps."""

    @classmethod
    def compress(cls, text: str) -> tuple[str, str]:
        """Compress log content."""
        cache_key = hashlib.sha256(text.encode()).hexdigest()[:16]
        lines = text.split("\n")
        seen_patterns: dict[str, int] = {}
        result_lines = []
        last_pattern = ""

        for line in lines:
            # Strip timestamp prefix
            pattern = re.sub(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?', '[TS]', line)
            pattern = re.sub(r'\[?\d{2}:\d{2}:\d{2}\]?', '[TS]', pattern)

            if pattern == last_pattern:
                seen_patterns[pattern] = seen_patterns.get(pattern, 1) + 1
            else:
                if last_pattern and seen_patterns.get(last_pattern, 1) > 1:
                    result_lines.append(f"[repeated {seen_patterns[last_pattern]}x] {last_pattern}")
                elif last_pattern:
                    result_lines.append(last_pattern)
                last_pattern = pattern
                seen_patterns[pattern] = 1

        if last_pattern:
            if seen_patterns.get(last_pattern, 1) > 1:
                result_lines.append(f"[repeated {seen_patterns[last_pattern]}x] {last_pattern}")
            else:
                result_lines.append(last_pattern)

        return "\n".join(result_lines), cache_key


class ContextCompressor:
    """
    Main compression engine. Routes content to specialized compressors,
    caches results, and provides retrieval for reversible compression.
    """

    def __init__(self, config: CompressorConfig) -> None:
        self.config = config
        self._cache = LRUCache(max_entries=config.cache_max_entries) if config.cache_enabled else None
        self._original_store: dict[str, str] = {}

    @staticmethod
    def estimate_tokens(text: str) -> int:
        """Rough token count estimation (4 chars ≈ 1 token)."""
        return max(1, len(text) // 4)

    async def compress(
        self,
        content: str,
        content_type: str | ContentType = ContentType.AUTO,
    ) -> CompressionResult:
        """
        Compress content to reduce token count.

        Args:
            content: The text content to compress.
            content_type: Hint for content type or 'auto' for auto-detection.

        Returns:
            CompressionResult with original and compressed text plus stats.
        """
        if isinstance(content_type, str):
            content_type = ContentType(content_type)

        if len(content) < self.config.min_content_length:
            return CompressionResult(
                original_text=content,
                compressed_text=content,
                original_tokens=self.estimate_tokens(content),
                compressed_tokens=self.estimate_tokens(content),
                compression_ratio=1.0,
                content_type=content_type,
                compression_time_ms=0.0,
            )

        # Check cache
        cache_key = hashlib.sha256(content.encode()).hexdigest()[:16]
        if self._cache:
            cached = self._cache.get(cache_key)
            if cached is not None:
                return cached

        start_time = time.perf_counter()

        # Route to appropriate compressor
        if content_type == ContentType.AUTO or not self.config.smart_routing:
            detected_type = ContentRouter.detect(content)
        else:
            detected_type = content_type

        if detected_type == ContentType.JSON and self.config.compress_json:
            compressed, ck = SmartCrusher.compress(content)
        elif detected_type == ContentType.CODE:
            compressed, ck = CodeCompressor.compress(content, self.config.preserve_docstrings)
        elif detected_type == ContentType.LOG and self.config.compress_logs:
            compressed, ck = LogCompressor.compress(content)
        else:
            compressed, ck = ProseCompressor.compress(content)

        elapsed_ms = (time.perf_counter() - start_time) * 1000

        result = CompressionResult(
            original_text=content,
            compressed_text=compressed,
            original_tokens=self.estimate_tokens(content),
            compressed_tokens=self.estimate_tokens(compressed),
            compression_ratio=len(compressed) / max(len(content), 1),
            content_type=detected_type,
            compression_time_ms=round(elapsed_ms, 2),
            cache_key=ck,
        )

        if self._cache:
            self._cache.put(ck, result)

        self._original_store[ck] = content

        return result

    def retrieve_original(self, cache_key: str) -> Optional[str]:
        """Retrieve original content by cache key (reversible compression)."""
        return self._original_store.get(cache_key)

    def get_stats(self) -> dict[str, Any]:
        """Get compressor statistics."""
        total_original = sum(r.original_tokens for r in (self._cache._cache.values() if self._cache else []))
        total_compressed = sum(r.compressed_tokens for r in (self._cache._cache.values() if self._cache else []))
        return {
            "cache_entries": len(self._cache._cache) if self._cache else 0,
            "total_original_tokens": total_original,
            "total_compressed_tokens": total_compressed,
            "overall_savings_pct": round((1 - total_compressed / max(total_original, 1)) * 100, 1),
            "stored_originals": len(self._original_store),
        }
