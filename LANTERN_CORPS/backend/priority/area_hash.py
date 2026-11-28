"""Hash table lookup structure for constant time area profile retrieval."""

from typing import Dict, Any, Optional


class AreaLookup:
    """Hash-table based lookup map for O(1) area and hotspot metadata indexing."""

    def __init__(self) -> None:
        """Initialize an empty area lookup table."""
        self._table: Dict[str, Dict[str, Any]] = {}

    def add(self, area_id: str, details: Dict[str, Any]) -> None:
        """Insert or update area details in the hash map.

        Args:
            area_id: String key identifying the area or cluster.
            details: Dictionary containing area attributes and statistics.
        """
        self._table[str(area_id)] = dict(details)

    def get(self, area_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve details for a given area ID in O(1) time.

        Args:
            area_id: String key of the area.

        Returns:
            Dictionary copy of area details if found, or None.
        """
        return self._table.get(str(area_id))

    def contains(self, area_id: str) -> bool:
        """Check if an area key exists within the lookup table.

        Args:
            area_id: String key to query.

        Returns:
            True if the area exists, False otherwise.
        """
        return str(area_id) in self._table

    def remove(self, area_id: str) -> bool:
        """Remove an area entry from the lookup table.

        Args:
            area_id: String key to remove.

        Returns:
            True if the entry existed and was deleted, False otherwise.
        """
        key = str(area_id)
        if key in self._table:
            del self._table[key]
            return True
        return False

    def get_all(self) -> Dict[str, Dict[str, Any]]:
        """Return a copy of all area mappings.

        Returns:
            Dictionary mapping area IDs to detail dictionaries.
        """
        return dict(self._table)

    def size(self) -> int:
        """Return total number of areas stored.

        Returns:
            Integer count of unique area entries.
        """
        return len(self._table)
