"""Offline dashboard smoke test; does not alter the real dataset."""
import shutil
import sqlite3
import tempfile
from pathlib import Path
import pandas as pd
from streamlit.testing.v1 import AppTest

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    shutil.copy2(Path(__file__).with_name("app.py"),root/"app.py")
    processed=root/"data"/"processed"
    processed.mkdir(parents=True)
    rows=[]
    for month in range(1,5):
        for i in range(1,13):
            rows.append(dict(InvoiceNo=f"{month}{i:02d}",StockCode=str(10000+i%7),Description=f"Product {i%7}",
                Quantity=i,InvoiceDate=f"2011-{month:02d}-{i:02d} 10:00:00",UnitPrice=2.25,
                CustomerID=str(i%5) if i!=12 else None,Country=["UK","USA","France"][i%3]))
    data=pd.DataFrame(rows)
    data.to_csv(processed/"retail_clean.csv",index=False)
    with sqlite3.connect(processed/"retail.db") as con:
        data.assign(Quantity=-1).iloc[:3].to_sql("cancellations",con,index=False)
    app=AppTest.from_file(str(root/"app.py"), default_timeout=30).run()
    assert not app.exception
    assert app.metric[1].value=="48"
    for page in app.radio[0].options[1:]:
        app.radio[0].set_value(page).run()
        assert not app.exception, (page, [e.message for e in app.exception])
    app.radio[0].set_value("Executive overview").run()
    app.multiselect[0].set_value(["USA"]).run()
    assert app.metric[1].value=="16"
    app.button[0].click().run()
    assert app.metric[1].value=="48"
    assert not app.exception
print("All eight dashboard pages, country selection and filter reset passed.")
