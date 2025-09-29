from neo4j_repository import Neo4jRepository


class OntologyRepository(Neo4jRepository):
    def get_ontology(self):
        return self.get_all_nodes_and_arcs()

    def get_ontology_parent_classes(self):
        query = """
        MATCH (c:Class)
        WHERE NOT (c)-[:SUBCLASS_OF]->(:Class)
        RETURN c
        """
        result = self.run_custom_query(query)
        return [self._collect_node(r["c"]) for r in result]

    def get_class(self, class_uri):
        return self.get_node_by_uri(class_uri)

    def get_class_parents(self, class_uri):
        query = """
        MATCH (c:Class {uri:$uri})-[:SUBCLASS_OF]->(p:Class)
        RETURN p
        """
        result = self.run_custom_query(query, {"uri": class_uri})
        return [self._collect_node(r["p"]) for r in result]

    def get_class_children(self, class_uri):
        query = """
        MATCH (p:Class {uri:$uri})<-[:SUBCLASS_OF]-(c:Class)
        RETURN c
        """
        result = self.run_custom_query(query, {"uri": class_uri})
        return [self._collect_node(r["c"]) for r in result]

    def get_class_objects(self, class_uri):
        query = """
        MATCH (o:Object)-[:rdf__type]->(c:Class {uri:$uri})
        RETURN o
        """
        result = self.run_custom_query(query, {"uri": class_uri})
        return [self._collect_node(r["o"]) for r in result]

    def update_class(self, class_uri, title=None, description=None):
        updates = {}
        if title:
            updates["title"] = title
        if description:
            updates["description"] = description
        return self.update_node(class_uri, updates)

    def create_class(self, title, description=None, parent_uri=None):
        params = {"title": title}
        if description:
            params["description"] = description
        node = self.create_node(["Class"], params)
        if parent_uri:
            self.add_class_parent(parent_uri, node["uri"])
        return node

    def delete_class(self, class_uri):
        query = """
        MATCH (c:Class {uri:$uri})
        OPTIONAL MATCH (c)<-[:SUBCLASS_OF*]-(descendants)
        OPTIONAL MATCH (c)<-[:rdf__type]-(obj:Object)
        DETACH DELETE c, descendants, obj
        """
        self.run_custom_query(query, {"uri": class_uri})
        return True

    def add_class_attribute(self, class_uri, title):
        prop = self.create_node(["DatatypeProperty"], {"title": title})
        self.create_arc(class_uri, prop["uri"], "domain")
        return prop

    def delete_class_attribute(self, prop_uri):
        return self.delete_node_by_uri(prop_uri)

    def add_class_object_attribute(self, class_uri, attr_name, range_class_uri):
        prop = self.create_node(["ObjectProperty"], {"title": attr_name})
        self.create_arc(class_uri, prop["uri"], "domain")
        self.create_arc(prop["uri"], range_class_uri, "range")
        return prop

    def delete_class_object_attribute(self, prop_uri):
        return self.delete_node_by_uri(prop_uri)

    def add_class_parent(self, parent_uri, target_uri):
        return self.create_arc(target_uri, parent_uri, "SUBCLASS_OF")

    def get_object(self, obj_uri):
        return self.get_node_by_uri(obj_uri)

    def delete_object(self, obj_uri):
        return self.delete_node_by_uri(obj_uri)

    def create_object(self, class_uri, title, description=None, extra_props=None):
        props = {"title": title}
        if description:
            props["description"] = description
        if extra_props:
            props.update(extra_props)
        obj = self.create_node(["Object"], props)
        self.create_arc(obj["uri"], class_uri, "rdf__type")
        return obj

    def update_object(self, obj_uri, updates):
        return self.update_node(obj_uri, updates)

    def collect_signature(self, class_uri):
        query = """
        MATCH (c:Class {uri:$uri})
        OPTIONAL MATCH (c)-[:domain]->(dp:DatatypeProperty)
        OPTIONAL MATCH (c)-[:domain]->(op:ObjectProperty)-[:range]->(rc:Class)
        RETURN collect(DISTINCT {title: dp.title, type:'datatype'}) as dprops,
               collect(DISTINCT {title: op.title, type:'object', range:rc.uri}) as oprops
        """
        result = self.run_custom_query(query, {"uri": class_uri})
        if not result:
            return {"datatype": [], "object": []}
        row = result[0]
        return {"datatype": row["dprops"], "object": row["oprops"]}
