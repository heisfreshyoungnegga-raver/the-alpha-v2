from typing import Any


class GraphitiClient:
    def __init__(self, enabled: bool = True) -> None:
        self._enabled = enabled
        self._nodes: dict[str, dict[str, Any]] = {}
        self._edges: list[dict[str, Any]] = []

    async def initialize(self) -> None:
        pass

    async def add_node(self, node_id: str, node_type: str, properties: dict[str, Any]) -> bool:
        if not self._enabled:
            return False
        self._nodes[node_id] = {"type": node_type, "properties": properties}
        return True

    async def add_edge(
        self, source: str, target: str, relation: str, properties: dict[str, Any] | None = None
    ) -> bool:
        if not self._enabled:
            return False
        self._edges.append(
            {
                "source": source,
                "target": target,
                "relation": relation,
                "properties": properties or {},
            }
        )
        return True

    async def get_related(self, node_id: str, relation: str | None = None) -> list[dict[str, Any]]:
        if not self._enabled:
            return []
        results = []
        for edge in self._edges:
            if edge["source"] == node_id or edge["target"] == node_id:
                if relation and edge["relation"] != relation:
                    continue
                other = edge["target"] if edge["source"] == node_id else edge["source"]
                node = self._nodes.get(other)
                if node:
                    results.append(
                        {
                            "node": {**node, "id": other},
                            "relation": edge["relation"],
                        }
                    )
        return results

    async def query(self, query_type: str, _params: dict[str, Any]) -> list[dict[str, Any]]:
        if not self._enabled:
            return []
        if query_type == "recent":
            return [{"id": nid, **node} for nid, node in list(self._nodes.items())[-5:]]
        return []

    async def clear(self) -> bool:
        self._nodes.clear()
        self._edges.clear()
        return True

    @property
    def node_count(self) -> int:
        return len(self._nodes)

    @property
    def edge_count(self) -> int:
        return len(self._edges)
