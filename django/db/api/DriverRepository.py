from .neo4j_repository import Neo4jRepository


class DriverRepository:
    def __init__(self, uri, user, password):
        self.driver = Neo4jRepository(uri, user, password)

    def close(self):
        self.driver.close()

    def get_all_nodes(self):
        return self.driver.get_all_nodes()

    def get_all_nodes_and_arcs(self):
        return self.driver.get_all_nodes_and_arcs()

    def get_node_by_uri(self, uri):
        return self.driver.get_node_by_uri(uri)

    def create_node(self, labels, params):
        return self.driver.create_node(labels, params)

    def create_arc(self, node1_uri, node2_uri, rel_type):
        return self.driver.create_arc(node1_uri, node2_uri, rel_type)

    def delete_node_by_uri(self, uri):
        return self.driver.delete_node_by_uri(uri)

    def delete_arc_by_id(self, arc_id):
        return self.driver.delete_arc_by_id(arc_id)

    def update_node(self, uri, params_to_update):
        return self.driver.update_node(uri, params_to_update)

    def run_custom_query(self, query, params=None):
        return self.driver.run_custom_query(query, params)


