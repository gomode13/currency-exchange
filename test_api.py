import requests
import json

BASE = "http://localhost:8000"

def test_get_currencies():
    r = requests.get(f"{BASE}/currencies")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_get_currency():
    r = requests.get(f"{BASE}/currency/USD")
    assert r.status_code == 200
    data = r.json()
    assert data["code"] == "USD"

def test_get_currency_404():
    r = requests.get(f"{BASE}/currency/XYZ")
    assert r.status_code == 404

def test_post_currency():
    r = requests.post(f"{BASE}/currencies", data={"name": "Test", "code": "TST", "sign": "T"})
    assert r.status_code == 201
    assert r.json()["code"] == "TST"

def test_post_currency_409():
    r = requests.post(f"{BASE}/currencies", data={"name": "Test", "code": "USD", "sign": "$"})
    assert r.status_code == 409

def test_post_currency_400():
    r = requests.post(f"{BASE}/currencies", data={"name": "Test"})  # missing fields
    assert r.status_code == 400

def test_get_exchange_rates():
    r = requests.get(f"{BASE}/exchangeRates")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_get_exchange_rate():
    r = requests.get(f"{BASE}/exchangeRate/USDRUB")
    assert r.status_code == 200
    data = r.json()
    assert data["baseCurrency"]["code"] == "USD"
    assert data["targetCurrency"]["code"] == "RUB"

def test_get_exchange_rate_404():
    r = requests.get(f"{BASE}/exchangeRate/USDXYZ")
    assert r.status_code == 404

def test_post_exchange_rate():
    # assumes currencies TST and USD exist; TST created above if order kept
    r = requests.post(f"{BASE}/exchangeRates", data={
        "baseCurrencyCode": "TST", "targetCurrencyCode": "USD", "rate": "1.5"
    })
    assert r.status_code == 201

def test_post_exchange_rate_409():
    r = requests.post(f"{BASE}/exchangeRates", data={
        "baseCurrencyCode": "USD", "targetCurrencyCode": "RUB", "rate": "90"
    })
    assert r.status_code == 409

def test_post_exchange_rate_400():
    r = requests.post(f"{BASE}/exchangeRates", data={
        "baseCurrencyCode": "USD"  # missing target and rate
    })
    assert r.status_code == 400

def test_patch_exchange_rate():
    r = requests.patch(f"{BASE}/exchangeRate/USDRUB", data={"rate": "92.5"})
    assert r.status_code == 200
    assert r.json()["rate"] == 92.5

def test_patch_exchange_rate_404():
    r = requests.patch(f"{BASE}/exchangeRate/USDXYZ", data={"rate": "1.0"})
    assert r.status_code == 404

def test_patch_exchange_rate_400():
    r = requests.patch(f"{BASE}/exchangeRate/USDRUB", data={})  # missing rate
    assert r.status_code == 400

def test_exchange_direct():
    r = requests.get(f"{BASE}/exchange", params={"from": "USD", "to": "RUB", "amount": "100"})
    assert r.status_code == 200
    data = r.json()
    assert data["baseCurrency"]["code"] == "USD"
    assert data["targetCurrency"]["code"] == "RUB"
    assert data["amount"] == 100.0
    assert data["convertedAmount"] == 100.0 * data["rate"]

def test_exchange_reverse():
    r = requests.get(f"{BASE}/exchange", params={"from": "RUB", "to": "USD", "amount": "1000"})
    assert r.status_code == 200
    data = r.json()
    assert data["baseCurrency"]["code"] == "RUB"
    assert data["targetCurrency"]["code"] == "USD"

def test_exchange_cross():
    # Requires EUR->USD and USD->RUB in DB
    r = requests.get(f"{BASE}/exchange", params={"from": "EUR", "to": "RUB", "amount": "50"})
    assert r.status_code == 200
    data = r.json()
    assert data["baseCurrency"]["code"] == "EUR"
    assert data["targetCurrency"]["code"] == "RUB"

def test_exchange_400_missing_param():
    r = requests.get(f"{BASE}/exchange", params={"from": "USD", "to": "RUB"})  # no amount
    assert r.status_code == 400

def test_exchange_400_bad_amount():
    r = requests.get(f"{BASE}/exchange", params={"from": "USD", "to": "RUB", "amount": "abc"})
    assert r.status_code == 400

def test_exchange_404():
    r = requests.get(f"{BASE}/exchange", params={"from": "USD", "to": "XYZ", "amount": "100"})
    assert r.status_code == 404

if __name__ == "__main__":
    # Run all tests manually
    for name, func in list(globals().items()):
        if name.startswith("test_") and callable(func):
            try:
                func()
                print(f"PASS {name}")
            except AssertionError:
                print(f"FAIL {name}")
            except Exception as e:
                print(f"ERROR {name}: {e}")