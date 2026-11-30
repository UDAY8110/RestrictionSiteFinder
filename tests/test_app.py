import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=20).run()

    def click(self, label):
        next(button for button in self.app.button if button.label == label).click().run()

    def test_example_and_filter(self):
        self.click("Load Example")
        self.click("Find Restriction Sites")
        self.assertFalse(self.app.exception)
        self.assertEqual([m.value for m in self.app.metric], ["25 nt", "3"])
        self.assertEqual(self.app.dataframe[1].value["Start (1-based)"].tolist(), [4, 12, 20])
        self.app.multiselect[0].set_value(["EcoRI"]).run()
        self.click("Find Restriction Sites")
        self.assertEqual(self.app.metric[1].value, "1")

    def test_errors_and_clear(self):
        self.app.text_area[0].set_value("ATGN").run()
        self.click("Find Restriction Sites")
        self.assertTrue(self.app.error)
        self.app.text_area[0].set_value("AAAAAA").run()
        self.click("Find Restriction Sites")
        self.assertEqual(self.app.metric[1].value, "0")
        self.click("Clear")
        self.assertEqual(self.app.text_area[0].value, "")
        self.assertFalse(self.app.exception)


if __name__ == "__main__":
    unittest.main()
