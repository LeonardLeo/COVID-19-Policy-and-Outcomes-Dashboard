import unittest
import pandas as pd
from timeseries_analysis import daily_changes,coverage,lag_association,ROOT
from data import load_data
class Tests(unittest.TestCase):
    def test_missing_and_revisions(self):
        f=pd.DataFrame({"CountryCode":["A"]*5,"Date":pd.to_datetime(["2020-01-01","2020-01-02","2020-01-03","2020-01-05","2020-01-06"]),"ConfirmedCases":[10,8,None,20,23],"ConfirmedDeaths":[0,0,0,1,1]})
        d=daily_changes(f);self.assertEqual(d.ConfirmedCases_daily.iloc[1],-2);self.assertTrue(pd.isna(d.ConfirmedCases_daily.iloc[2]));self.assertTrue(pd.isna(d.ConfirmedCases_daily.iloc[3]));self.assertEqual(d.ConfirmedCases_daily.iloc[4],3)
    def test_actual_data(self):
        f=load_data(ROOT/"data");d=daily_changes(f);self.assertEqual(len(d),14013);self.assertEqual(len(coverage(f)),81)
        self.assertTrue(d.groupby("CountryCode").head(1).ConfirmedCases_daily.isna().all())
        self.assertGreater(lag_association(d,7)["eligible_countries"],0)
if __name__=="__main__":unittest.main()
