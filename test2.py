import unittest
from lab2 import OntologyRepository

NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASS = "test12345"


class TestDomainOntology(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo = OntologyRepository(NEO4J_URI, NEO4J_USER, NEO4J_PASS)

        # КЛАССЫ
        cls.place = cls.repo.create_class("место", "Любое место")
        cls.country = cls.repo.create_class("страна", "Страна", parent_uri=cls.place["uri"])
        cls.city = cls.repo.create_class("город", "Город", parent_uri=cls.place["uri"])
        cls.author = cls.repo.create_class("автор", "Автор произведений")
        cls.character = cls.repo.create_class("персонаж", "Литературный персонаж")
        cls.trait = cls.repo.create_class("характеристика", "Черта характера")

        # СВОЙСТВА
        cls.dp_fio = cls.repo.add_class_attribute(cls.author["uri"], "ФИО")
        cls.op_birth = cls.repo.add_class_object_attribute(cls.author["uri"], "рождение", cls.city["uri"])
        cls.op_died = cls.repo.add_class_object_attribute(cls.character["uri"], "умер в", cls.place["uri"])
        cls.op_trait = cls.repo.add_class_object_attribute(cls.character["uri"], "имеет характеристику", cls.trait["uri"])

        # ОБЪЕКТЫ
        cls.pushkin = cls.repo.create_object(cls.author["uri"], "Пушкин", "Поэт")
        cls.esenin = cls.repo.create_object(cls.author["uri"], "Есенин", "Поэт")
        cls.moldova = cls.repo.create_object(cls.country["uri"], "Румыния", "Страна")
        cls.ryazan = cls.repo.create_object(cls.city["uri"], "Рязань", "Город")
        cls.nazon = cls.repo.create_object(cls.character["uri"], "Назон", "Персонаж")
        cls.onegin = cls.repo.create_object(cls.character["uri"], "Онегин", "Персонаж")
        cls.sufferer = cls.repo.create_object(cls.trait["uri"], "страдалец")
        cls.genius = cls.repo.create_object(cls.trait["uri"], "гений")

        # СВЯЗИ ОБЪЕКТОВ
        cls.repo.create_arc(cls.esenin["uri"], cls.ryazan["uri"], "рождение")
        cls.repo.create_arc(cls.nazon["uri"], cls.moldova["uri"], "умер в")
        cls.repo.create_arc(cls.onegin["uri"], cls.genius["uri"], "имеет характеристику")

    @classmethod
    def tearDownClass(cls):
        # чистим всё
        for node in [cls.place, cls.country, cls.city, cls.author, cls.character, cls.trait]:
            cls.repo.delete_class(node["uri"])
        cls.repo.close()

    def test_class_hierarchy(self):
        children = self.repo.get_class_children(self.place["uri"])
        titles = [c["properties"]["title"] for c in children]
        self.assertIn("страна", titles)
        self.assertIn("город", titles)

    def test_signature_author(self):
        sig = self.repo.collect_signature(self.author["uri"])
        titles = [d["title"] for d in sig["datatype"]] + [o["title"] for o in sig["object"]]
        self.assertIn("ФИО", titles)
        self.assertIn("рождение", titles)

    def test_signature_character(self):
        sig = self.repo.collect_signature(self.character["uri"])
        obj_titles = [o["title"] for o in sig["object"]]
        self.assertIn("умер в", obj_titles)
        self.assertIn("имеет характеристику", obj_titles)

    def test_get_class_objects(self):
        objs = self.repo.get_class_objects(self.author["uri"])
        titles = [o["properties"]["title"] for o in objs]
        self.assertIn("Пушкин", titles)
        self.assertIn("Есенин", titles)

    def test_delete_class_object_attribute(self):
        prop = self.repo.add_class_object_attribute(self.author["uri"], "тестовое свойство", self.city["uri"])
        self.repo.delete_class_object_attribute(prop["uri"])
        self.assertIsNone(self.repo.get_node_by_uri(prop["uri"]))

    def test_add_class_parent(self):
        new_parent = self.repo.create_class("новый родитель", "Описание")
        child = self.repo.create_class("новый ребенок", "Описание")
        self.repo.add_class_parent(new_parent["uri"], child["uri"])
        parents = self.repo.get_class_parents(child["uri"])
        parent_titles = [p["properties"]["title"] for p in parents]
        self.assertIn("новый родитель", parent_titles)

    def test_object_relationships(self):
        # Есенин -> рождение -> Рязань
        q1 = """
        MATCH (a:Object {title:'Есенин'})-[r:`рождение`]->(b:Object {title:'Рязань'})
        RETURN r
        """
        self.assertTrue(len(self.repo.run_custom_query(q1)) > 0)

        # Назон -> умер в -> Румыния
        q2 = """
        MATCH (a:Object {title:'Назон'})-[r:`умер в`]->(b:Object {title:'Румыния'})
        RETURN r
        """
        self.assertTrue(len(self.repo.run_custom_query(q2)) > 0)

        # Онегин -> имеет характеристику -> гений
        q3 = """
        MATCH (a:Object {title:'Онегин'})-[r:`имеет характеристику`]->(b:Object {title:'гений'})
        RETURN r
        """
        self.assertTrue(len(self.repo.run_custom_query(q3)) > 0)

    def test_update_and_delete_object(self):
        o = self.repo.create_object(self.character["uri"], "ТестПерсонаж", "desc")
        self.repo.update_object(o["uri"], {"description": "новое"})
        upd = self.repo.get_object(o["uri"])
        self.assertEqual(upd["properties"]["description"], "новое")
        self.repo.delete_object(o["uri"])
        self.assertIsNone(self.repo.get_object(o["uri"]))

    def test_chain_relationships(self):
        # Проверяем изначальную цепочку Есенин -> Рязань -> город -> место
        query_chain = """
        MATCH (a:Object {title:'Есенин'})-[:`рождение`]->(b:Object {title:'Рязань'})
        MATCH (b)-[:rdf__type]->(c:Class {title:'город'})
        MATCH (c)-[:SUBCLASS_OF]->(p:Class {title:'место'})
        RETURN a,b,c,p
        """
        result = self.repo.run_custom_query(query_chain)
        self.assertTrue(len(result) > 0, "Цепочка Есенин -> Рязань -> город -> место должна существовать")

        # Удаляем Рязань
        self.repo.delete_object(self.ryazan["uri"])

        # Проверяем, что цепочка с Есениным больше не существует
        result_after = self.repo.run_custom_query(query_chain)
        self.assertEqual(len(result_after), 0, "После удаления Рязани цепочка должна исчезнуть")

        # Проверяем, что иерархия город -> место осталась
        query_hierarchy = """
        MATCH (c:Class {title:'город'})-[:SUBCLASS_OF]->(p:Class {title:'место'})
        RETURN c,p
        """
        hierarchy_result = self.repo.run_custom_query(query_hierarchy)
        self.assertTrue(len(hierarchy_result) > 0, "Иерархия город -> место должна сохраниться")

        # Восстанавливаем Рязань для следующих тестов
        self.ryazan = self.repo.create_object(self.city["uri"], "Рязань", "Город")
        self.repo.create_arc(self.esenin["uri"], self.ryazan["uri"], "рождение")


    def test_subclass_chain_and_root_children(self):
        # Создаём дополнительный промежуточный класс
        geo_object = self.repo.create_class("географический объект", "Geo object", parent_uri=self.place["uri"])
        city_ext = self.repo.create_class("городок", "Маленький город", parent_uri=geo_object["uri"])

        # Проверяем цепочку городок -> географический объект -> место
        query_chain = """
        MATCH (c:Class {title:'городок'})-[:SUBCLASS_OF]->(mid:Class {title:'географический объект'})
        MATCH (mid)-[:SUBCLASS_OF]->(p:Class {title:'место'})
        RETURN c, mid, p
        """
        result = self.repo.run_custom_query(query_chain)
        self.assertTrue(len(result) > 0, "Цепочка городок -> географический объект -> место должна существовать")

        # Проверяем всех детей корня место
        children = self.repo.get_class_children(self.place["uri"])
        child_titles = [c["properties"]["title"] for c in children]
        self.assertIn("страна", child_titles)
        self.assertIn("город", child_titles)
        self.assertIn("географический объект", child_titles)

        # Удаляем промежуточный класс и проверяем, что цепочка ломается
        self.repo.delete_class(geo_object["uri"])
        query_after = """
        MATCH (c:Class {title:'городок'})-[:SUBCLASS_OF]->(p:Class {title:'место'})
        RETURN c,p
        """
        result_after = self.repo.run_custom_query(query_after)
        self.assertEqual(len(result_after), 0, "После удаления географического объекта цепочка городок -> место должна исчезнуть")

        # Чистим за собой
        self.repo.delete_class(city_ext["uri"])

    def test_get_ontology_arcs(self):
        """Проверяем, что в онтологии есть хотя бы несколько SUBCLASS_OF"""
        ontology = self.repo.get_ontology()

        subclass_arcs = []
        for node in ontology:
            for arc in node.get("arcs", []):
                if arc.get("uri") == "SUBCLASS_OF":
                    subclass_arcs.append(arc)

        self.assertTrue(len(subclass_arcs) > 0)

    def test_get_class(self):
        """получение узла класса по URI"""
        cls_node = self.repo.get_class(self.city["uri"])
        self.assertEqual(cls_node["properties"]["title"], "город")

    def test_get_class_parents(self):
        """получение родительских классов"""
        parents = self.repo.get_class_parents(self.city["uri"])
        parent_titles = [p["properties"]["title"] for p in parents]
        self.assertIn("место", parent_titles)

    def test_get_ontology_parent_classes(self):
        """Проверяем получение корневых классов онтологии"""
        root_classes = self.repo.get_ontology_parent_classes()
        root_titles = [c["properties"]["title"] for c in root_classes]

        # В нашей тестовой онтологии корневые классы "место", "автор", "персонаж", "характеристика"
        self.assertIn("место", root_titles)
        self.assertIn("автор", root_titles)
        self.assertIn("персонаж", root_titles)
        self.assertIn("характеристика", root_titles)

        # Проверяем, что дочерние классы не попали в корневые
        self.assertNotIn("страна", root_titles)
        self.assertNotIn("город", root_titles)

if __name__ == "__main__":
    unittest.main()
