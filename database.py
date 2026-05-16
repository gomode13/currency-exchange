import sqlite3

db_path = "identifier.sqlite"


def get_db():
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT ID as id, Code as code, FullName as name, Sign as sign FROM Currencies"
        )
        rows = cursor.fetchall()
    return [dict(row) for row in rows]


def get_currency_by_code(code):
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT ID as id, Code as code, FullName as name, Sign as sign FROM Currencies WHERE code = ?",
            (code,),
        )
        row = cursor.fetchone()
    if row:
        return dict(row)
    return None


def post_currency_to_db(name, code, sign):
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Currencies (Code, FullName, Sign) VALUES (?,?,?)",
            (code, name, sign),
        )
        conn.commit()
        return cursor.lastrowid


def get_exchange_rates():
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
                       SELECT ER.ID       as id,
                              BC.ID       as base_id,
                              BC.Code     as base_code,
                              BC.FullName as base_name,
                              BC.Sign     as base_sign,
                              TC.ID       as target_id,
                              TC.Code     as target_code,
                              TC.FullName as target_name,
                              TC.Sign     as target_sign,
                              ER.Rate     as rate
                       FROM ExchangeRates AS ER
                                JOIN Currencies AS BC ON (ER.BaseCurrencyId = BC.ID)
                                JOIN Currencies AS TC ON (ER.TargetCurrencyId = TC.ID)
                       """)
        rows = cursor.fetchall()
    return [dict(row) for row in rows]


def get_exchange_rate_by_code(base_code, target_code):
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            """
                       SELECT ER.ID       as id,
                              BC.ID       as base_id,
                              BC.Code     as base_code,
                              BC.FullName as base_name,
                              BC.Sign     as base_sign,
                              TC.ID       as target_id,
                              TC.Code     as target_code,
                              TC.FullName as target_name,
                              TC.Sign     as target_sign,
                              ER.Rate     as rate
                       from ExchangeRates AS ER
                                JOIN Currencies AS BC ON (ER.BaseCurrencyId = BC.ID)
                                JOIN Currencies AS TC ON (ER.TargetCurrencyId = TC.ID)
                       WHERE BC.CODE = ?
                         AND TC.Code = ?""",
            (
                base_code,
                target_code,
            ),
        )
        row = cursor.fetchone()
    if row:
        return dict(row)
    return None


def post_exchange_rate_to_db(base_code, target_code, rate):
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.cursor()
        base_row = cursor.execute(
            "SELECT Currencies.ID FROM Currencies WHERE Code = ?", (base_code,)
        ).fetchone()
        if base_row is None:
            return None
        base_id = base_row[0]
        target_row = cursor.execute(
            "SELECT Currencies.ID FROM Currencies WHERE Code = ?", (target_code,)
        ).fetchone()
        if target_row is None:
            return None
        target_id = target_row[0]
        cursor.execute(
            "INSERT INTO ExchangeRates (BaseCurrencyId, TargetCurrencyId, Rate) VALUES (?, ?, ?)",
            (base_id, target_id, rate),
        )
        conn.commit()
        return cursor.lastrowid


def update_exchange_rate(base_code, target_code, new_rate):
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        cursor = conn.cursor()
        base_id = cursor.execute(
            "SELECT ID FROM Currencies WHERE Code = ?", (base_code,)
        ).fetchone()
        if base_id is None:
            return None
        target_id = cursor.execute(
            "SELECT ID FROM Currencies WHERE Code = ?", (target_code,)
        ).fetchone()
        if target_id is None:
            return None
        cursor.execute(
            """UPDATE ExchangeRates
                          SET Rate = ?
                          WHERE BaseCurrencyId = ?
                            AND TargetCurrencyId = ?""",
            (
                new_rate,
                base_id[0],
                target_id[0],
            ),
        )
        conn.commit()
        return cursor.lastrowid
