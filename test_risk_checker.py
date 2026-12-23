import unittest
from risk_checker import score_account

BASE = dict(account_id="t", on_time_payments=24, late_payments=0, failed_payments=0,
            identity_verified=True, business_verified=True, avg_daily_spend=50,
            today_spend=55, billing_country_changed=False,
            payment_method_changed_recently=False, login_country_mismatch=False,
            current_limit=500)

class TestRisk(unittest.TestCase):
    def test_trusted_minimal_gradual(self):
        r = score_account(BASE); self.assertEqual(r["risk_level"], "minimal")
        self.assertEqual(r["recommended_limit"], 750)
    def test_unverified_flagged(self):
        r = score_account({**BASE, "identity_verified": False})
        self.assertIn("identity_not_verified", r["flags"]); self.assertGreaterEqual(r["risk_score"], 25)
    def test_spike_and_geo_high(self):
        r = score_account({**BASE, "today_spend": 500, "billing_country_changed": True,
                           "login_country_mismatch": True, "failed_payments": 1,
                           "identity_verified": False})
        self.assertEqual(r["risk_level"], "high"); self.assertEqual(r["action"], "pause_and_review")
        self.assertEqual(r["recommended_limit"], 500)
    def test_short_history(self):
        r = score_account({**BASE, "on_time_payments": 1})
        self.assertIn("short_payment_history", r["flags"])
    def test_no_avg_spend(self):
        r = score_account({**BASE, "avg_daily_spend": 0, "today_spend": 100})
        self.assertIn("extreme_spend_spike", r["flags"])
    def test_score_capped(self):
        r = score_account({**BASE, "on_time_payments": 0, "late_payments": 9, "failed_payments": 9,
                           "identity_verified": False, "business_verified": False,
                           "today_spend": 9999, "billing_country_changed": True,
                           "payment_method_changed_recently": True, "login_country_mismatch": True})
        self.assertLessEqual(r["risk_score"], 100)
    def test_medium_holds_limit(self):
        r = score_account({**BASE, "identity_verified": False, "today_spend": 160})
        self.assertEqual(r["risk_level"], "medium"); self.assertEqual(r["recommended_limit"], 500)

if __name__ == "__main__": unittest.main()
