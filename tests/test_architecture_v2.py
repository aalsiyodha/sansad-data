import unittest
from collectors.temporal import bounds,interval,seat_slot
from collectors.source_guards import csv_rows
from collectors.historical_model import historical_seat

class ArchitectureTests(unittest.TestCase):
    def test_partial(self):
        self.assertEqual(bounds("1952")[2],"year")
        self.assertEqual(bounds("1952-02")[1].day,29)
        self.assertEqual(interval("1952-12","1952")["end_precision"],"year")
        with self.assertRaises(ValueError): interval("1953","1952")
    def test_slots(self):
        self.assertNotEqual(seat_slot("a","b",1),seat_slot("a","b",2))
    def test_privacy(self):
        self.assertEqual(csv_rows(b"id,private\n1,secret\n",["id"],["id"]),[{"id":"1"}])
    def test_corruption(self):
        for raw in (b"<html>error",b"id,x\n1\n",b"id,id\n1,2"):
            with self.assertRaises(ValueError): csv_rows(raw,["id"],["id"])
    def test_drop(self):
        with self.assertRaises(ValueError): csv_rows(b"id\n1\n",["id"],["id"],100)
