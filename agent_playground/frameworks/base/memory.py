"""Base Memory protocol for agent state management.

This module defines the common interface for memory/state management
that agents use to persist information across interactions.
"""

from __future__ import annotations

from abc import abstractmethod
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class Memory(Protocol):
    """Protocol defining the common interface for agent memory.

    Memory provides a key-value store for agents to persist state,
    conversation history, or other information across interactions.

    Example:
        >>> class SimpleMemory:
        ...     def __init__(self) -> None:
        ...         self._store: dict[str, Any] = {}
        ...
        ...     def add(self, key: str, value: Any) -> None:
        ...         self._store[key] = value
        ...
        ...     def get(self, key: str) -> Any | None:
        ...         return self._store.get(key)
        ...
        ...     def clear(self) -> None:
        ...         self._store.clear()
        ...
        >>> memory = SimpleMemory()
        >>> isinstance(memory, Memory)
        True
    """

    @abstractmethod
    def add(self, key: str, value: Any) -> None:
        """Add or update a value in memory.

        Args:
            key: The key to store the value under.
            value: The value to store.
        """
        ...

    @abstractmethod
    def get(self, key: str) -> Any | None:
        """Retrieve a value from memory.

        Args:
            key: The key to retrieve.

        Returns:
            The stored value, or None if not found.
        """
        ...

    @abstractmethod
    def clear(self) -> None:
        """Clear all stored values from memory."""
        ...


class BaseMemory:
    """Base class providing a simple in-memory implementation.

    This can be used directly for simple use cases or subclassed
    for more sophisticated storage backends.

    Example:
        >>> memory = BaseMemory()
        >>> memory.add("user_name", "Alice")
        >>> memory.get("user_name")
        'Alice'
        >>> memory.clear()
        >>> memory.get("user_name") is None
        True
    """

    def __init__(self) -> None:
        """Initialize the memory store."""
        self._store: dict[str, Any] = {}

    def add(self, key: str, value: Any) -> None:
        """Add or update a value in memory."""
        self._store[key] = value

    def get(self, key: str) -> Any | None:
        """Retrieve a value from memory."""
        return self._store.get(key)

    def clear(self) -> None:
        """Clear all stored values from memory."""
        self._store.clear()

    def keys(self) -> list[str]:
        """Return all keys in memory."""
        return list(self._store.keys())

    def values(self) -> list[Any]:
        """Return all values in memory."""
        return list(self._store.values())

    def items(self) -> list[tuple[str, Any]]:
        """Return all key-value pairs in memory."""
        return list(self._store.items())

    def __len__(self) -> int:
        """Return the number of items in memory."""
        return len(self._store)

    def __contains__(self, key: str) -> bool:
        """Check if a key exists in memory."""
        return key in self._store
