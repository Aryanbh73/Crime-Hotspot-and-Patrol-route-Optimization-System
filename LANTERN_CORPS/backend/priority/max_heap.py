"""Max-heap priority queue implementation using heapq with negated values."""

import heapq
import math
from typing import Dict, Any, Tuple, List, Optional


class MaxHeap:
    """Max-heap priority queue backed by Python's heapq with negated priorities.

    Maintains highest-priority items at the top and uses an internal monotonic
    sequence counter to avoid direct comparisons between dictionary items on ties.
    Handles NaN, None, Infinity, and invalid numerical inputs safely.
    """

    def __init__(self) -> None:
        """Initialize an empty MaxHeap."""
        self._heap: List[Tuple[float, int, float, Dict[str, Any]]] = []
        self._counter: int = 0

    def insert(self, priority: float, item: Dict[str, Any]) -> None:
        """Insert an item with an associated priority score.

        Args:
            priority: Numerical priority score. Larger values denote higher priority.
            item: Associated dictionary payload.
        """
        # Validate priority to prevent NaN / None poisoning
        if priority is None:
            clean_p = 0.0
        else:
            try:
                clean_p = float(priority)
                if math.isnan(clean_p) or math.isinf(clean_p):
                    clean_p = 0.0
            except (ValueError, TypeError):
                clean_p = 0.0

        self._counter += 1
        # Store (-priority, counter, original_priority, item)
        heapq.heappush(self._heap, (-clean_p, self._counter, clean_p, item))

    def peek(self) -> Tuple[float, Dict[str, Any]]:
        """Return the highest priority item without removing it.

        Returns:
            Tuple of (priority, item).

        Raises:
            IndexError: If the heap is empty.
        """
        if self.is_empty():
            raise IndexError("peek from an empty MaxHeap")
        _, _, orig_priority, item = self._heap[0]
        return orig_priority, item

    def pop_max(self) -> Tuple[float, Dict[str, Any]]:
        """Remove and return the highest priority element.

        Returns:
            Tuple of (priority, item).

        Raises:
            IndexError: If the heap is empty.
        """
        if self.is_empty():
            raise IndexError("pop_max from an empty MaxHeap")
        _, _, orig_priority, item = heapq.heappop(self._heap)
        return orig_priority, item

    def is_empty(self) -> bool:
        """Check whether the heap has no elements.

        Returns:
            True if empty, False otherwise.
        """
        return len(self._heap) == 0

    def size(self) -> int:
        """Return the current number of elements in the heap.

        Returns:
            Integer size of the heap.
        """
        return len(self._heap)

    def __len__(self) -> int:
        """Support len() on MaxHeap."""
        return len(self._heap)

    def get_all_sorted(self) -> List[Tuple[float, Dict[str, Any]]]:
        """Return all elements sorted in descending order of priority.

        The operation is non-destructive to the underlying heap structure.

        Returns:
            List of (priority, item) tuples ordered from highest to lowest priority.
        """
        # Create a shallow copy of the heap list and pop all elements to maintain exact heap order
        heap_copy = list(self._heap)
        sorted_elements: List[Tuple[float, Dict[str, Any]]] = []
        while heap_copy:
            _, _, orig_priority, item = heapq.heappop(heap_copy)
            sorted_elements.append((orig_priority, item))
        return sorted_elements
