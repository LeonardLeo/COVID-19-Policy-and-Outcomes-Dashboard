import unittest
from pathlib import Path
from app import create_app, figures, DATA_DIR
from data import load_data, quality_summary, slice_view, METRICS


class HistoricalSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame=load_data(DATA_DIR)
    def test_actual_keys_and_dates(self):
        info=quality_summary(self.frame)
        self.assertGreater(info["rows"],10000)
        self.assertEqual(info["duplicate_country_dates"],0)
        self.assertEqual(info["date_start"],"2020-03-01")
        self.assertEqual(info["date_end"],"2020-05-20")
    def test_missing_values_not_filled(self):
        self.assertGreater(self.frame.ConfirmedCases.isna().sum(),0)
        snap,obs,_=slice_view(self.frame,"ConfirmedCases","2020-03-01","All regions",[])
        self.assertLess(len(obs),len(snap))
        self.assertFalse(obs.ConfirmedCases.isna().any())
    def test_every_indicator_and_empty_selection(self):
        for metric in METRICS:
            a,b,rows,total,count=figures(self.frame,metric,"2020-05-20","All regions",["GBR","ITA"])
            self.assertEqual(len(rows),count)
            self.assertLessEqual(count,total)
            self.assertEqual(len(a.data),1)
            self.assertGreaterEqual(len(b.data),1)
        a,b,rows,total,count=figures(self.frame,"ConfirmedCases","2020-05-20","NOT A REGION",[])
        self.assertEqual((len(rows),total,count),(0,0,0))
    def test_region_does_not_duplicate_rows(self):
        self.assertFalse(self.frame.duplicated(["CountryCode","Date"]).any())
        date="2020-05-20"
        region=self.frame.Region.iloc[0]
        snap,_,selected=slice_view(self.frame,"StringencyIndex",date,region,[])
        self.assertTrue(snap.Region.eq(region).all())
        self.assertTrue(selected.empty)
    def test_dash_routes(self):
        app=create_app(self.frame)
        client=app.server.test_client()
        self.assertEqual(client.get("/").status_code,200)
        self.assertEqual(client.get("/_dash-layout").status_code,200)
        self.assertEqual(client.get("/_dash-dependencies").status_code,200)
        self.assertEqual(len(app.callback_map),1)


if __name__=="__main__":
    unittest.main()
