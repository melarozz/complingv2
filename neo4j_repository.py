import uuid
from neo4j import GraphDatabase
from neo4j.graph import Node, Relationship
from neo4j.exceptions import Neo4jError


class TArc(dict):
    id: int
    uri: str
    node_uri_from: str
    node_uri_to: str


class TNode(dict):
    id: int
    uri: str
    labels: list
    properties: dict
    arcs: list


class Neo4jRepository:

    def __init__(self, uri, user, password):
        # Connect to Neo4j
        try:
            self._driver = GraphDatabase.driver(uri, auth=(user, password))
            self._driver.verify_connectivity()
            print("Connected to Neo4j.")
        except Neo4jError as e:
            print(f"Connection failed: {e}")
            self._driver = None

    def close(self):
        # Close connection
        if self._driver:
            self._driver.close()
            print("Connection closed.")

    @staticmethod
    def generate_random_string(length=12):
        # Generate random string
        return uuid.uuid4().hex[:length]

    @staticmethod
    def _collect_node(node: Node):
        # Convert Neo4j node to dict
        return {
            "id": node.element_id,
            "uri": node.get("uri"),
            "labels": list(node.labels),
            "properties": dict(node.items())
        }

    @staticmethod
    def _collect_arc(arc: Relationship):
        # Convert Neo4j relationship to dict
        return {
            "id": arc.element_id,
            "uri": arc.type,
            "node_uri_from": arc.start_node.get("uri"),
            "node_uri_to": arc.end_node.get("uri"),
        }

    def _get_nodes_with_relationships(self, session, uris=None):
        # Get nodes and their relationships
        if uris:
            query = """
            MATCH (n) WHERE n.uri IN $uris
            OPTIONAL MATCH (n)-[r]->(m)
            RETURN n, collect(r) as arcs
            """
            result = session.run(query, uris=uris)
        else:
            query = """
            MATCH (n)
            OPTIONAL MATCH (n)-[r]->(m)
            RETURN n, collect(r) as arcs
            """
            result = session.run(query)

        nodes_map = {}
        for record in result:
            node_data = record["n"]
            node_uri = node_data.get("uri")
            if node_uri not in nodes_map:
                nodes_map[node_uri] = self._collect_node(node_data)
                nodes_map[node_uri]["arcs"] = []
            for arc in record["arcs"]:
                if arc is not None:
                    nodes_map[node_uri]["arcs"].append(self._collect_arc(arc))

        return list(nodes_map.values())

    def get_all_nodes(self):
        # Return all nodes
        query = "MATCH (n) RETURN n"
        nodes = []
        with self._driver.session() as session:
            result = session.run(query)
            for record in result:
                nodes.append(self._collect_node(record["n"]))
        return nodes

    def get_all_nodes_and_arcs(self):
        # Return all nodes and arcs
        with self._driver.session() as session:
            return self._get_nodes_with_relationships(session)

    def get_nodes_by_labels(self, labels):
        # Return nodes by labels
        if not labels:
            return []
        labels_str = ":" + ":".join(f"`{label}`" for label in labels)
        query = f"MATCH (n{labels_str}) RETURN n"
        with self._driver.session() as session:
            result = session.run(query)
            return [self._collect_node(record["n"]) for record in result]

    def get_node_by_uri(self, uri):
        # Return one node by uri (with arcs)
        with self._driver.session() as session:
            nodes = self._get_nodes_with_relationships(session, uris=[uri])
            return nodes[0] if nodes else None

    def create_node(self, labels, params):
        # Create node
        params["uri"] = self.generate_random_string()
        labels_str = ":" + ":".join(f"`{label}`" for label in labels) if labels else ""
        query = f"CREATE (n{labels_str} $params) RETURN n"
        with self._driver.session() as session:
            result = session.run(query, params=params).single()
        return self._collect_node(result["n"]) if result else None

    def create_arc(self, node1_uri, node2_uri, rel_type):
        # Create relationship
        query = f"""
        MATCH (a {{uri: $uri1}})
        MATCH (b {{uri: $uri2}})
        CREATE (a)-[r:`{rel_type}`]->(b)
        RETURN r, a, b
        """
        with self._driver.session() as session:
            result = session.run(query, uri1=node1_uri, uri2=node2_uri).single()
        if result:
            r, a, b = result["r"], result["a"], result["b"]
            return {
                "id": r.element_id,
                "uri": r.type,
                "node_uri_from": a["uri"],
                "node_uri_to": b["uri"],
            }
        return None

    def delete_node_by_uri(self, uri):
        # Delete node
        query = """
        MATCH (n {uri: $uri})
        DETACH DELETE n
        RETURN count(n) as c
        """
        with self._driver.session() as session:
            result = session.run(query, uri=uri).single()
            return result["c"] > 0

    def delete_arc_by_id(self, arc_id):
        # Delete relationship by id
        query = """
        MATCH ()-[r]-() WHERE elementId(r) = $id
        DELETE r
        RETURN count(r) as c
        """
        with self._driver.session() as session:
            result = session.run(query, id=str(arc_id)).single()
            return result["c"] > 0

    def update_node(self, uri, params_to_update):
        # Update node properties
        if not params_to_update:
            return self.get_node_by_uri(uri)
        query = """
        MATCH (n {uri: $uri})
        SET n += $props
        RETURN n
        """
        with self._driver.session() as session:
            result = session.run(query, uri=uri, props=params_to_update).single()
            return self._collect_node(result["n"]) if result else None

    def run_custom_query(self, query, params=None):
        # Run any custom Cypher query
        params = params or {}
        with self._driver.session() as session:
            result = session.run(query, **params)
            return [record for record in result]
