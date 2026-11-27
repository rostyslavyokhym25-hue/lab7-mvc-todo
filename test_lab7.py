import io
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from unittest.mock import patch
from uuid import uuid4

from controller import KontrolerZavdan
from model import SkhovyshcheZavdan, StatusZavdannia
from view import KonsolnyiVyvid


class TestyModeliZavdan(unittest.TestCase):
    def setUp(self):
        self.skhovyshche = SkhovyshcheZavdan()
        self.dt = datetime(2026, 12, 1, 14, 30)

    def test_stvoryty_zavdannia(self):
        task = self.skhovyshche.stvoryty_zavdannia("Zrobyty lab 7", self.dt)
        self.assertEqual(task.description, "Zrobyty lab 7")
        self.assertEqual(task.schedule_for, self.dt)
        self.assertEqual(task.status, StatusZavdannia.TODO)
        self.assertEqual(len(self.skhovyshche.otrymaty_vsi()), 1)

    def test_zminyty_status(self):
        task = self.skhovyshche.stvoryty_zavdannia("Test statusu", self.dt)
        self.skhovyshche.zminyty_status(task.id, StatusZavdannia.IN_PROGRESS)
        self.assertEqual(self.skhovyshche.otrymaty_za_id(task.id).status, StatusZavdannia.IN_PROGRESS)

        self.skhovyshche.zminyty_status(task.id, StatusZavdannia.DONE)
        self.assertEqual(self.skhovyshche.otrymaty_za_id(task.id).status, StatusZavdannia.DONE)

    def test_vydalyty_zavdannia(self):
        task = self.skhovyshche.stvoryty_zavdannia("Na vydalennia", self.dt)
        self.assertTrue(self.skhovyshche.vydalyty_zavdannia(task.id))
        self.assertEqual(len(self.skhovyshche.otrymaty_vsi()), 0)
        with self.assertRaises(KeyError):
            self.skhovyshche.vydalyty_zavdannia(task.id)

    def test_redahuvaty_zavdannia(self):
        task = self.skhovyshche.stvoryty_zavdannia("Staryi opys", self.dt)
        new_dt = datetime(2026, 12, 5, 18, 0)
        self.skhovyshche.redahuvaty_zavdannia(task.id, new_description="Novyi opys", new_schedule_for=new_dt)
        updated = self.skhovyshche.otrymaty_za_id(task.id)
        self.assertEqual(updated.description, "Novyi opys")
        self.assertEqual(updated.schedule_for, new_dt)

    def test_vidfiltruvaty_za_statusom(self):
        t1 = self.skhovyshche.stvoryty_zavdannia("Task 1", self.dt)
        t2 = self.skhovyshche.stvoryty_zavdannia("Task 2", self.dt)
        self.skhovyshche.zminyty_status(t2.id, StatusZavdannia.DONE)

        todo_list = self.skhovyshche.vidfiltruvaty_za_statusom(StatusZavdannia.TODO)
        done_list = self.skhovyshche.vidfiltruvaty_za_statusom(StatusZavdannia.DONE)
        self.assertEqual(len(todo_list), 1)
        self.assertEqual(todo_list[0].id, t1.id)
        self.assertEqual(len(done_list), 1)
        self.assertEqual(done_list[0].id, t2.id)

    def test_otrymaty_neisnuiuchyi_id(self):
        with self.assertRaises(KeyError):
            self.skhovyshche.otrymaty_za_id(uuid4())


class TestyKontroleraTaVyvodu(unittest.TestCase):
    def setUp(self):
        self.skhovyshche = SkhovyshcheZavdan()
        self.vyvid = KonsolnyiVyvid()
        self.kontroler = KontrolerZavdan(self.skhovyshche, self.vyvid)

    def test_povnyi_stsenarii_kontrolera(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.kontroler.obroboty_stvorennya("Vyvchyty MVC", "2026-12-10 10:00")
            task = self.skhovyshche.otrymaty_vsi()[0]
            tid = str(task.id)

            self.kontroler.obroboty_zminu_statusu(tid, "InProgress")
            self.kontroler.obroboty_redahuvannia(tid, "Vyvchyty MVC i coverage", "2026-12-11 12:00")
            self.kontroler.obroboty_pokaz_za_id(tid)
            self.kontroler.obroboty_filtr_za_statusom("InProgress")
            self.kontroler.obroboty_pokaz_vsikh()
            self.kontroler.obroboty_vydalennia(tid)
            self.kontroler.obroboty_pokaz_vsikh()

        output = buf.getvalue()
        self.assertIn("Zavdannia stvoreno!", output)
        self.assertIn("Vyvchyty MVC i coverage", output)
        self.assertIn("Spysok zavdan porozhnii.", output)

    def test_pomylky_validatsii_kontrolera(self):
        with self.assertRaises(ValueError):
            self.kontroler.obroboty_stvorennya("   ", "2026-12-10 10:00")

        with self.assertRaises(ValueError):
            self.kontroler.rozparsyty_status("Unknown")

        task = self.skhovyshche.stvoryty_zavdannia("Test", datetime(2026, 12, 10, 10, 0))
        with self.assertRaises(ValueError):
            self.kontroler.obroboty_zminu_statusu(str(task.id), "ToDo")

    def test_tsykl_meniu_while_true(self):
        inputs = [
            "1", "Pershe zavdannia", "2026-12-15 09:00",
            "5",
            "99",
            "0",
        ]
        buf = io.StringIO()
        with patch("builtins.input", side_effect=inputs), redirect_stdout(buf):
            self.kontroler.zapustyty_tsykl()

        output = buf.getvalue()
        self.assertIn("Pershe zavdannia", output)
        self.assertIn("Nevirnyi punkt meniu.", output)
        self.assertIn("Zavershennia roboty.", output)


if __name__ == "__main__":
    unittest.main()