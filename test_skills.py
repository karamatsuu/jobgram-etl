import unittest

from skills import split_skills


class SkillTests(unittest.TestCase):
    def test_lists(self):
        self.assertEqual(split_skills("  Python, PYTHON; SQL| Java\n• Git • C#"),
                         {"python", "sql", "java", "git", "c#"})

    def test_aliases_and_boundaries(self):
        self.assertEqual(split_skills("React. Js, ReactJS, JS, JavaScript, Node.js"),
                         {"react", "javascript", "node.js"})
        self.assertEqual(split_skills("PostgreSQL, MySQL, NoSQL"), {"postgresql", "mysql", "nosql"})
        self.assertEqual(split_skills("C++, C#, .NET, CI/CD, UI/UX"), {"c++", "c#", ".net", "ci/cd", "ui/ux"})

    def test_real_requirements(self):
        self.assertEqual(split_skills("Proficiency in HTML5, CSS3, and JavaScript"), {"html", "css", "javascript"})
        self.assertEqual(split_skills("Experience with React or Angular"), {"react", "angular"})
        self.assertEqual(split_skills("???? ?????? ? Git, ??????"), {"git"})
        self.assertEqual(split_skills("OÆzbek tili, O‘zbek tili, O?zbek tili"), {"o'zbek tili"})

    def test_noise(self):
        self.assertFalse(split_skills("18-30 yosh; ???; N/A; ; null; 123; Male/Female"))
        self.assertFalse(split_skills(""))


if __name__ == "__main__":
    unittest.main()
