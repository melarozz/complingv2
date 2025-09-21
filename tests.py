import unittest
from neo4j_repository import Neo4jRepository

NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "test12345"


class TestNeo4jRepository(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # connect once before all tests
        cls.repo = Neo4jRepository(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
        if not cls.repo._driver:
            raise ConnectionError("Could not connect to Neo4j")

    @classmethod
    def tearDownClass(cls):
        # close driver after all tests
        cls.repo.close()

    def setUp(self):
        # clean database before each test
        self.repo.run_custom_query("MATCH (n) DETACH DELETE n")

    def test_01_create_user(self):
        """Create a User node."""
        user = self.repo.create_node(["User"], {"username": "alice"})
        self.assertIsNotNone(user)
        self.assertIn("User", user["labels"])
        self.assertEqual(user["properties"]["username"], "alice")

    def test_02_get_all_users(self):
        """Get all users from DB."""
        self.repo.create_node(["User"], {"username": "alice"})
        self.repo.create_node(["User"], {"username": "bob"})
        users = self.repo.get_all_nodes()
        self.assertEqual(len(users), 2)

    def test_03_get_user_by_uri(self):
        """Find user by unique URI."""
        created = self.repo.create_node(["User"], {"username": "charlie"})
        uri = created["uri"]
        fetched = self.repo.get_node_by_uri(uri)
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched["properties"]["username"], "charlie")

    def test_04_get_users_by_label(self):
        """Query users by label."""
        self.repo.create_node(["User"], {"username": "alice"})
        self.repo.create_node(["User"], {"username": "bob"})
        self.repo.create_node(["Group"], {"title": "admins"})
        users = self.repo.get_nodes_by_labels(["User"])
        self.assertEqual(len(users), 2)

    def test_05_update_user(self):
        """Update user properties."""
        user = self.repo.create_node(["User"], {"username": "dave", "role": "member"})
        uri = user["uri"]
        updated = self.repo.update_node(uri, {"role": "admin"})
        self.assertEqual(updated["properties"]["role"], "admin")
        self.assertEqual(updated["properties"]["username"], "dave")  # still exists

    def test_06_delete_user(self):
        """Delete a user node."""
        user = self.repo.create_node(["User"], {"username": "eve"})
        uri = user["uri"]
        deleted = self.repo.delete_node_by_uri(uri)
        self.assertTrue(deleted)
        self.assertIsNone(self.repo.get_node_by_uri(uri))

    def test_07_create_follow(self):
        """Create relationship between users."""
        alice = self.repo.create_node(["User"], {"username": "alice"})
        bob = self.repo.create_node(["User"], {"username": "bob"})
        rel = self.repo.create_arc(alice["uri"], bob["uri"], "FOLLOWS")
        self.assertIsNotNone(rel)
        self.assertEqual(rel["uri"], "FOLLOWS")

    def test_08_get_users_with_follows(self):
        """Get users together with their relationships."""
        alice = self.repo.create_node(["User"], {"username": "alice"})
        bob = self.repo.create_node(["User"], {"username": "bob"})
        self.repo.create_arc(alice["uri"], bob["uri"], "FOLLOWS")

        users = self.repo.get_all_nodes_and_arcs()
        alice_data = next((u for u in users if u["properties"]["username"] == "alice"), None)

        self.assertIsNotNone(alice_data)
        self.assertEqual(len(alice_data["arcs"]), 1)
        self.assertEqual(alice_data["arcs"][0]["uri"], "FOLLOWS")

    def test_09_delete_follow(self):
        """Delete a relationship."""
        alice = self.repo.create_node(["User"], {"username": "alice"})
        bob = self.repo.create_node(["User"], {"username": "bob"})
        rel = self.repo.create_arc(alice["uri"], bob["uri"], "FOLLOWS")
        deleted = self.repo.delete_arc_by_id(rel["id"])
        self.assertTrue(deleted)
        alice_after = self.repo.get_node_by_uri(alice["uri"])
        self.assertEqual(len(alice_after["arcs"]), 0)


if __name__ == '__main__':
    unittest.main()
