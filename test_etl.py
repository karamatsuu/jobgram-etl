import unittest

from etl import impute, iso_date, make_occupations, make_skills


class TransformTests(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(iso_date("2024-11-17 18:21:30"), "2024-11-17")
        self.assertEqual(iso_date("29.02.2024"), "2024-02-29")
        with self.assertRaises(ValueError):
            iso_date("2024-02-30")

    def test_impute_only_from_observed(self):
        groups = {1: 1, 2: 1, 3: 1, 4: 2, 5: 3, 6: 0}
        salaries = {1: (3_000_001, "reported"), 2: (6_000_000, "reported"),
                    3: (None, "negotiable"), 4: (12_000_000, "reported"),
                    5: (None, "empty"), 6: (None, "ambiguous")}
        out = impute(salaries, groups, list(groups.items()))
        self.assertEqual(out[3], (1, 4_500_001, "occupation", "negotiable"))
        self.assertEqual(out[5], (None, 7_000_000, "global", "empty"))
        self.assertEqual(out[6], (None, 7_000_000, "global", "ambiguous"))
        with self.assertRaises(ValueError):
            impute({1: (None, "empty")}, {1: 1}, [(1, 1)])

        extra = impute(salaries, groups, [*groups.items(), (5, 2)])
        self.assertEqual(extra[5], (2, 12_000_000, "occupation", "empty"))

    def test_locations(self):
        from locations import region
        row = {"country_code": "UZ", "is_remote_work": "0"}
        for city, expected in [("Toshkent", "Toshkent shahri"), ("Toshkent tumani", "Toshkent viloyati"),
                               ("Qarshi", "Qashqadaryo"), ("Farg'ona", "Farg‘ona"),
                               ("Toshkent va Jizzax", "Hudud aniqlanmagan")]:
            self.assertEqual(region(dict(row, city=city)), expected)

    def test_skills_unique_per_job(self):
        rows = [{"job_id": "12", "skill": "Python, SQL; JAVA"},
                {"job_id": "12", "skill": " python "},
                {"job_id": "13", "skill": "Python"},
                {"job_id": "14", "skill": "Excel"}]
        dim, links = make_skills(rows, {12, 13})
        self.assertEqual(len(dim), 3)
        self.assertEqual(len(links), 4)
        self.assertEqual(make_skills(rows[::-1], {12, 13}), (dim, links))

    def test_primary_and_secondary_occupations(self):
        jobs = {1: {"job_name": "Office"}, 2: {"job_name": "Kuryer"}}
        rows = [{"id": "10", "job_id": "1", "occupation": "Front-end Developer"},
                {"id": "2", "job_id": "1", "occupation": "Sales"},
                {"id": "4", "job_id": "2", "occupation": "????"}]
        dim, primary, links, it = make_occupations(rows, jobs)
        self.assertEqual(dict(dim)[primary[1]], "sales")
        self.assertEqual(dict(dim)[primary[2]], "kuryer")
        self.assertEqual(len(links), 3)
        self.assertEqual(it, {1})
