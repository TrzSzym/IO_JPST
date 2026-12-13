"""
Testy reguły modelu F02 (sprawdz_dostepnosc_przewoznika) – bez kontrolera i widoku.
Każdy test startuje od świeżej bazy z seed.sql (ten sam stan początkowy).
Stan startowy: przewoźnik #4 (24 000 kg) realizuje ZL/2026/0003 w dniu 2026-11-18,
ZL/2026/0002 (Opłacone, 11 500 kg) ma załadunek 2026-11-22.
"""
import os
import tempfile
import unittest

from app import create_app
from db import get_db, init_db
from models.zlecenie import (
    oplac_zlecenie,
    przydziel_przewoznika,
    sprawdz_dostepnosc_przewoznika,
    utworz_zapytanie,
    wycen_zlecenie,
)


class RegulaDostepnosciPrzewoznikaTest(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.app = create_app({"TESTING": True, "DATABASE": self.db_path})
        self.ctx = self.app.app_context()
        self.ctx.push()
        init_db(seed=True)
        self.db = get_db()

    def tearDown(self):
        self.ctx.pop()
        os.close(self.db_fd)
        os.unlink(self.db_path)

    def _zlecenie(self, id_zlecenia):
        return self.db.execute("SELECT * FROM Zlecenia WHERE id_zlecenia = ?", (id_zlecenia,)).fetchone()

    def _przewoznik(self, id_przewoznika):
        return self.db.execute("SELECT * FROM Przewoznici WHERE id_przewoznika = ?", (id_przewoznika,)).fetchone()

    def _oplacone_zlecenie_na_dzien(self, data):
        ok, _, nr = utworz_zapytanie(1, "Palety testowe", "2000", False, "Łódź", "Gdynia", data)
        self.assertTrue(ok)
        id_z = self.db.execute("SELECT id_zlecenia FROM Zlecenia WHERE nr_zlecenia = ?", (nr,)).fetchone()[0]
        self.assertTrue(wycen_zlecenie(id_z, 3, "1500")[0])
        self.assertTrue(oplac_zlecenie(id_z)[0])
        return id_z

    def test_wolny_termin_i_wystarczajaca_ladownosc(self):
        ok, komunikat = sprawdz_dostepnosc_przewoznika(self.db, self._zlecenie(2), self._przewoznik(4))
        self.assertTrue(ok)
        self.assertIsNone(komunikat)

    def test_za_mala_ladownosc(self):
        ok, komunikat = sprawdz_dostepnosc_przewoznika(self.db, self._zlecenie(2), self._przewoznik(5))
        self.assertFalse(ok)
        self.assertIn("nie posiada wolnych pojazdów", komunikat)
        self.assertIn("3500 kg", komunikat)

    def test_kolizja_terminu(self):
        id_z = self._oplacone_zlecenie_na_dzien("2026-11-18")
        ok, komunikat = sprawdz_dostepnosc_przewoznika(self.db, self._zlecenie(id_z), self._przewoznik(4))
        self.assertFalse(ok)
        self.assertIn("ZL/2026/0003", komunikat)
        self.assertIn("Zmień datę załadunku", komunikat)

    def test_kolizja_nie_zapisuje_przydzialu(self):
        id_z = self._oplacone_zlecenie_na_dzien("2026-11-18")
        ok, _ = przydziel_przewoznika(id_z, 4)
        self.assertFalse(ok)
        z = self._zlecenie(id_z)
        self.assertEqual(z["status"], "Opłacone")
        self.assertIsNone(z["id_przewoznika"])

    def test_inny_dzien_nie_koliduje(self):
        id_z = self._oplacone_zlecenie_na_dzien("2026-11-19")
        ok, _ = przydziel_przewoznika(id_z, 4)
        self.assertTrue(ok)
        self.assertEqual(self._zlecenie(id_z)["status"], "W transporcie")


if __name__ == "__main__":
    unittest.main()
