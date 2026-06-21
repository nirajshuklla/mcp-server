# -*- coding: utf-8 -*-
import sqlite3

DB_PATH = r'expenses.db'
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

results = []

def tc(tc_id, name, passed, reason=""):
    status = "PASS" if passed else "FAIL"
    results.append({"id": tc_id, "name": name, "status": status, "reason": reason})

def reset_test_data():
    cur.execute("DELETE FROM expenses WHERE id > 11")
    conn.commit()

# ─────────────────────────────────────────────
# TC-READ-01: Read all records
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT * FROM expenses ORDER BY id")
    rows = cur.fetchall()
    tc("TC-READ-01", "Read all records", len(rows) == 11, f"Expected 11, got {len(rows)}")
except Exception as e:
    tc("TC-READ-01", "Read all records", False, str(e))

# ─────────────────────────────────────────────
# TC-READ-02: Read by valid ID
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT * FROM expenses WHERE id=1")
    row = cur.fetchone()
    tc("TC-READ-02", "Read by valid ID (id=1)", row is not None and dict(row)['category'] == 'Groceries', "Record not found or mismatch")
except Exception as e:
    tc("TC-READ-02", "Read by valid ID (id=1)", False, str(e))

# ─────────────────────────────────────────────
# TC-READ-03: Read by non-existent ID
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT * FROM expenses WHERE id=9999")
    row = cur.fetchone()
    tc("TC-READ-03", "Read by non-existent ID (id=9999)", row is None, "Should return None but got a record")
except Exception as e:
    tc("TC-READ-03", "Read by non-existent ID (id=9999)", False, str(e))

# ─────────────────────────────────────────────
# TC-READ-04: Read by category filter
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT * FROM expenses WHERE category='Food'")
    rows = cur.fetchall()
    tc("TC-READ-04", "Read by category filter (Food)", len(rows) == 3, f"Expected 3 Food records, got {len(rows)}")
except Exception as e:
    tc("TC-READ-04", "Read by category filter (Food)", False, str(e))

# ─────────────────────────────────────────────
# TC-READ-05: Read by date range
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT * FROM expenses WHERE date BETWEEN '2026-06-10' AND '2026-06-12'")
    rows = cur.fetchall()
    tc("TC-READ-05", "Read by date range (Jun 10-12)", len(rows) == 3, f"Expected 3, got {len(rows)}")
except Exception as e:
    tc("TC-READ-05", "Read by date range (Jun 10-12)", False, str(e))

# ─────────────────────────────────────────────
# TC-READ-06: Read ordered by amount DESC
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT amount FROM expenses ORDER BY amount DESC")
    rows = cur.fetchall()
    amounts = [dict(r)['amount'] for r in rows]
    tc("TC-READ-06", "Read ordered by amount DESC", amounts == sorted(amounts, reverse=True), "Order mismatch")
except Exception as e:
    tc("TC-READ-06", "Read ordered by amount DESC", False, str(e))

# ─────────────────────────────────────────────
# TC-ADD-01: Insert valid expense
# ─────────────────────────────────────────────
try:
    reset_test_data()
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (250.75, 'Groceries', 'Weekly shopping', '2026-06-20')")
    conn.commit()
    new_id = cur.lastrowid
    cur.execute("SELECT * FROM expenses WHERE id=?", (new_id,))
    row = dict(cur.fetchone())
    tc("TC-ADD-01", "Insert valid expense", row['amount'] == 250.75 and row['category'] == 'Groceries', "Data mismatch after insert")
    cur.execute("DELETE FROM expenses WHERE id=?", (new_id,)); conn.commit()
except Exception as e:
    tc("TC-ADD-01", "Insert valid expense", False, str(e))

# ─────────────────────────────────────────────
# TC-ADD-02: Insert with minimum amount (0.01)
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (0.01, 'Misc', 'Penny expense', '2026-06-20')")
    conn.commit(); new_id = cur.lastrowid
    cur.execute("SELECT amount FROM expenses WHERE id=?", (new_id,))
    val = cur.fetchone()[0]
    tc("TC-ADD-02", "Insert min amount (0.01)", val == 0.01, f"Got {val}")
    cur.execute("DELETE FROM expenses WHERE id=?", (new_id,)); conn.commit()
except Exception as e:
    tc("TC-ADD-02", "Insert min amount (0.01)", False, str(e))

# ─────────────────────────────────────────────
# TC-ADD-03: Insert large amount
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (999999.99, 'Investment', 'Big purchase', '2026-06-20')")
    conn.commit(); new_id = cur.lastrowid
    cur.execute("SELECT amount FROM expenses WHERE id=?", (new_id,))
    val = cur.fetchone()[0]
    tc("TC-ADD-03", "Insert large amount (999999.99)", val == 999999.99, f"Got {val}")
    cur.execute("DELETE FROM expenses WHERE id=?", (new_id,)); conn.commit()
except Exception as e:
    tc("TC-ADD-03", "Insert large amount (999999.99)", False, str(e))

# ─────────────────────────────────────────────
# TC-ADD-04: Insert zero amount (boundary)
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (0, 'Test', 'Zero amount', '2026-06-20')")
    conn.commit(); new_id = cur.lastrowid
    cur.execute("SELECT amount FROM expenses WHERE id=?", (new_id,))
    val = cur.fetchone()[0]
    tc("TC-ADD-04", "Insert zero amount (boundary check)", val == 0, f"Got {val}")
    cur.execute("DELETE FROM expenses WHERE id=?", (new_id,)); conn.commit()
except Exception as e:
    tc("TC-ADD-04", "Insert zero amount (boundary check)", False, str(e))

# ─────────────────────────────────────────────
# TC-ADD-05: Insert negative amount (should ideally fail/be flagged)
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (-50, 'Refund', 'Negative amount', '2026-06-20')")
    conn.commit(); new_id = cur.lastrowid
    cur.execute("SELECT amount FROM expenses WHERE id=?", (new_id,))
    val = cur.fetchone()[0]
    tc("TC-ADD-05", "Insert negative amount (should be rejected)", False, f"DB accepted negative amount {val} - no constraint enforced")
    cur.execute("DELETE FROM expenses WHERE id=?", (new_id,)); conn.commit()
except Exception as e:
    tc("TC-ADD-05", "Insert negative amount (should be rejected)", True, "")

# ─────────────────────────────────────────────
# TC-ADD-06: Insert without description (nullable check)
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (100, 'Food', NULL, '2026-06-20')")
    conn.commit(); new_id = cur.lastrowid
    cur.execute("SELECT description FROM expenses WHERE id=?", (new_id,))
    val = cur.fetchone()[0]
    tc("TC-ADD-06", "Insert with NULL description", val is None, f"Expected None, got {val}")
    cur.execute("DELETE FROM expenses WHERE id=?", (new_id,)); conn.commit()
except Exception as e:
    tc("TC-ADD-06", "Insert with NULL description", False, str(e))

# ─────────────────────────────────────────────
# TC-ADD-07: Insert without category (NOT NULL check)
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (100, NULL, 'No category', '2026-06-20')")
    conn.commit()
    tc("TC-ADD-07", "Insert NULL category (should be rejected)", False, "DB accepted NULL category - NOT NULL constraint missing")
    cur.execute("DELETE FROM expenses WHERE id=?", (cur.lastrowid,)); conn.commit()
except Exception as e:
    tc("TC-ADD-07", "Insert NULL category (should be rejected)", True, "")

# ─────────────────────────────────────────────
# TC-ADD-08: Insert without amount (NOT NULL check)
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (NULL, 'Food', 'No amount', '2026-06-20')")
    conn.commit()
    tc("TC-ADD-08", "Insert NULL amount (should be rejected)", False, "DB accepted NULL amount - NOT NULL constraint missing")
    cur.execute("DELETE FROM expenses WHERE id=?", (cur.lastrowid,)); conn.commit()
except Exception as e:
    tc("TC-ADD-08", "Insert NULL amount (should be rejected)", True, "")

# ─────────────────────────────────────────────
# TC-ADD-09: Insert future date
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (500, 'Travel', 'Future trip', '2099-12-31')")
    conn.commit(); new_id = cur.lastrowid
    cur.execute("SELECT date FROM expenses WHERE id=?", (new_id,))
    val = cur.fetchone()[0]
    tc("TC-ADD-09", "Insert future date (2099-12-31)", val == '2099-12-31', f"Got {val}")
    cur.execute("DELETE FROM expenses WHERE id=?", (new_id,)); conn.commit()
except Exception as e:
    tc("TC-ADD-09", "Insert future date (2099-12-31)", False, str(e))

# ─────────────────────────────────────────────
# TC-ADD-10: Insert past date
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (50, 'OldEntry', 'Old record', '2000-01-01')")
    conn.commit(); new_id = cur.lastrowid
    cur.execute("SELECT date FROM expenses WHERE id=?", (new_id,))
    val = cur.fetchone()[0]
    tc("TC-ADD-10", "Insert past date (2000-01-01)", val == '2000-01-01', f"Got {val}")
    cur.execute("DELETE FROM expenses WHERE id=?", (new_id,)); conn.commit()
except Exception as e:
    tc("TC-ADD-10", "Insert past date (2000-01-01)", False, str(e))

# ─────────────────────────────────────────────
# TC-ADD-11: Insert invalid date (month=13)
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (88, 'Health', 'Bad date', '2026-13-01')")
    conn.commit(); new_id = cur.lastrowid
    tc("TC-ADD-11", "Insert invalid date month=13 (should be rejected)", False, "DB accepted invalid date '2026-13-01' - no date validation")
    cur.execute("DELETE FROM expenses WHERE id=?", (new_id,)); conn.commit()
except Exception as e:
    tc("TC-ADD-11", "Insert invalid date month=13 (should be rejected)", True, "")

# ─────────────────────────────────────────────
# TC-UPD-01: Update amount of existing record
# ─────────────────────────────────────────────
try:
    cur.execute("UPDATE expenses SET amount=999.99 WHERE id=1")
    conn.commit()
    cur.execute("SELECT amount FROM expenses WHERE id=1")
    val = cur.fetchone()[0]
    tc("TC-UPD-01", "Update amount for id=1", val == 999.99, f"Expected 999.99, got {val}")
    cur.execute("UPDATE expenses SET amount=20.0 WHERE id=1"); conn.commit()
except Exception as e:
    tc("TC-UPD-01", "Update amount for id=1", False, str(e))

# ─────────────────────────────────────────────
# TC-UPD-02: Update category of existing record
# ─────────────────────────────────────────────
try:
    cur.execute("UPDATE expenses SET category='UpdatedCat' WHERE id=2")
    conn.commit()
    cur.execute("SELECT category FROM expenses WHERE id=2")
    val = cur.fetchone()[0]
    tc("TC-UPD-02", "Update category for id=2", val == 'UpdatedCat', f"Got {val}")
    cur.execute("UPDATE expenses SET category='Food' WHERE id=2"); conn.commit()
except Exception as e:
    tc("TC-UPD-02", "Update category for id=2", False, str(e))

# ─────────────────────────────────────────────
# TC-UPD-03: Update non-existent record
# ─────────────────────────────────────────────
try:
    cur.execute("UPDATE expenses SET amount=100 WHERE id=9999")
    conn.commit()
    tc("TC-UPD-03", "Update non-existent record (id=9999)", cur.rowcount == 0, f"rowcount={cur.rowcount}, expected 0")
except Exception as e:
    tc("TC-UPD-03", "Update non-existent record (id=9999)", False, str(e))

# ─────────────────────────────────────────────
# TC-UPD-04: Update date to invalid value
# ─────────────────────────────────────────────
try:
    cur.execute("UPDATE expenses SET date='not-a-date' WHERE id=3")
    conn.commit()
    cur.execute("SELECT date FROM expenses WHERE id=3")
    val = cur.fetchone()[0]
    tc("TC-UPD-04", "Update to invalid date (should be rejected)", False, f"DB accepted invalid date 'not-a-date' - no constraint")
    cur.execute("UPDATE expenses SET date='2026-06-11' WHERE id=3"); conn.commit()
except Exception as e:
    tc("TC-UPD-04", "Update to invalid date (should be rejected)", True, "")

# ─────────────────────────────────────────────
# TC-DEL-01: Delete existing record
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (1.0, 'DelTest', 'To be deleted', '2026-06-20')")
    conn.commit(); del_id = cur.lastrowid
    cur.execute("DELETE FROM expenses WHERE id=?", (del_id,)); conn.commit()
    cur.execute("SELECT * FROM expenses WHERE id=?", (del_id,))
    row = cur.fetchone()
    tc("TC-DEL-01", "Delete existing record", row is None, "Record still exists after delete")
except Exception as e:
    tc("TC-DEL-01", "Delete existing record", False, str(e))

# ─────────────────────────────────────────────
# TC-DEL-02: Delete non-existent record
# ─────────────────────────────────────────────
try:
    cur.execute("DELETE FROM expenses WHERE id=9999")
    conn.commit()
    tc("TC-DEL-02", "Delete non-existent record (id=9999)", cur.rowcount == 0, f"rowcount={cur.rowcount}")
except Exception as e:
    tc("TC-DEL-02", "Delete non-existent record (id=9999)", False, str(e))

# ─────────────────────────────────────────────
# TC-DEL-03: Verify record count after delete
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT COUNT(*) FROM expenses")
    count = cur.fetchone()[0]
    tc("TC-DEL-03", "Record count intact after test deletes (expect 11)", count == 11, f"Got {count}")
except Exception as e:
    tc("TC-DEL-03", "Record count intact after test deletes (expect 11)", False, str(e))

# ─────────────────────────────────────────────
# TC-AGG-01: SUM of all amounts
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT SUM(amount) FROM expenses")
    total = cur.fetchone()[0]
    expected = 20+150+500+1200+80+300+60+999+450+200+75
    tc("TC-AGG-01", f"SUM of all amounts (expected {expected})", round(total, 2) == expected, f"Got {total}")
except Exception as e:
    tc("TC-AGG-01", "SUM of all amounts", False, str(e))

# ─────────────────────────────────────────────
# TC-AGG-02: SUM grouped by category
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT category, SUM(amount) as total FROM expenses GROUP BY category ORDER BY category")
    rows = cur.fetchall()
    tc("TC-AGG-02", "SUM grouped by category", len(rows) > 0, "No grouped results")
    for r in rows:
        print(f"  {dict(r)['category']}: {dict(r)['total']}")
except Exception as e:
    tc("TC-AGG-02", "SUM grouped by category", False, str(e))

# ─────────────────────────────────────────────
# TC-AGG-03: AVG amount
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT AVG(amount) FROM expenses")
    avg = cur.fetchone()[0]
    expected_avg = (20+150+500+1200+80+300+60+999+450+200+75) / 11
    tc("TC-AGG-03", "AVG of all amounts", round(avg, 4) == round(expected_avg, 4), f"Got {avg}, expected {expected_avg}")
except Exception as e:
    tc("TC-AGG-03", "AVG of all amounts", False, str(e))

# ─────────────────────────────────────────────
# TC-AGG-04: MAX and MIN amount
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT MAX(amount), MIN(amount) FROM expenses")
    row = cur.fetchone()
    tc("TC-AGG-04", "MAX=1200, MIN=20", row[0] == 1200 and row[1] == 20, f"MAX={row[0]}, MIN={row[1]}")
except Exception as e:
    tc("TC-AGG-04", "MAX and MIN amount", False, str(e))

# ─────────────────────────────────────────────
# TC-AGG-05: COUNT per category
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT category, COUNT(*) as cnt FROM expenses GROUP BY category ORDER BY category")
    rows = {dict(r)['category']: dict(r)['cnt'] for r in cur.fetchall()}
    tc("TC-AGG-05", "COUNT per category (Food=3, Groceries=3, Transport=2)", rows.get('Food') == 3 and rows.get('Groceries') == 3 and rows.get('Transport') == 2, f"Got {rows}")
except Exception as e:
    tc("TC-AGG-05", "COUNT per category", False, str(e))

# ─────────────────────────────────────────────
# TC-SRCH-01: Search by partial description
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT * FROM expenses WHERE description LIKE '%lunch%' COLLATE NOCASE")
    rows = cur.fetchall()
    tc("TC-SRCH-01", "Search partial description LIKE '%lunch%'", len(rows) == 1, f"Expected 1, got {len(rows)}")
except Exception as e:
    tc("TC-SRCH-01", "Search partial description", False, str(e))

# ─────────────────────────────────────────────
# TC-SRCH-02: Search by amount range
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT * FROM expenses WHERE amount BETWEEN 100 AND 500")
    rows = cur.fetchall()
    tc("TC-SRCH-02", "Search amount BETWEEN 100 AND 500", len(rows) == 4, f"Expected 4, got {len(rows)}")
except Exception as e:
    tc("TC-SRCH-02", "Search amount range", False, str(e))

# ─────────────────────────────────────────────
# TC-SRCH-03: Search case-insensitive category
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT * FROM expenses WHERE category = 'groceries' COLLATE NOCASE")
    rows = cur.fetchall()
    tc("TC-SRCH-03", "Case-insensitive category search (groceries)", len(rows) == 3, f"Expected 3, got {len(rows)}")
except Exception as e:
    tc("TC-SRCH-03", "Case-insensitive category search", False, str(e))

# ─────────────────────────────────────────────
# TC-SRCH-04: Search non-existent category
# ─────────────────────────────────────────────
try:
    cur.execute("SELECT * FROM expenses WHERE category = 'NonExistent'")
    rows = cur.fetchall()
    tc("TC-SRCH-04", "Search non-existent category returns empty", len(rows) == 0, f"Got {len(rows)} records")
except Exception as e:
    tc("TC-SRCH-04", "Search non-existent category", False, str(e))

# ─────────────────────────────────────────────
# TC-INTG-01: Schema validation - all columns exist
# ─────────────────────────────────────────────
try:
    cur.execute("PRAGMA table_info(expenses)")
    cols = [dict(r)['name'] for r in cur.fetchall()]
    expected_cols = {'id', 'amount', 'category', 'description', 'date'}
    tc("TC-INTG-01", "Schema has all required columns", expected_cols.issubset(set(cols)), f"Cols found: {cols}")
except Exception as e:
    tc("TC-INTG-01", "Schema validation", False, str(e))

# ─────────────────────────────────────────────
# TC-INTG-02: Primary key auto-increment
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (1, 'PKTest', 'pk test', '2026-06-20')")
    conn.commit(); id1 = cur.lastrowid
    cur.execute("INSERT INTO expenses (amount, category, description, date) VALUES (2, 'PKTest', 'pk test2', '2026-06-20')")
    conn.commit(); id2 = cur.lastrowid
    tc("TC-INTG-02", "Primary key auto-increment", id2 > id1, f"id1={id1}, id2={id2}")
    cur.execute("DELETE FROM expenses WHERE category='PKTest'"); conn.commit()
except Exception as e:
    tc("TC-INTG-02", "Primary key auto-increment", False, str(e))

# ─────────────────────────────────────────────
# TC-INTG-03: Duplicate ID insert rejection
# ─────────────────────────────────────────────
try:
    cur.execute("INSERT INTO expenses (id, amount, category, description, date) VALUES (1, 999, 'Dup', 'Duplicate ID', '2026-06-20')")
    conn.commit()
    tc("TC-INTG-03", "Duplicate primary key rejected", False, "DB accepted duplicate ID=1")
    cur.execute("DELETE FROM expenses WHERE id=1 AND category='Dup'"); conn.commit()
except Exception as e:
    tc("TC-INTG-03", "Duplicate primary key rejected", True, "")

# ─────────────────────────────────────────────
# TC-INTG-04: Transaction rollback
# ─────────────────────────────────────────────
try:
    conn2 = sqlite3.connect(DB_PATH)
    conn2.execute("INSERT INTO expenses (amount, category, description, date) VALUES (777, 'RollbackTest', 'Will rollback', '2026-06-20')")
    conn2.rollback()
    cur.execute("SELECT * FROM expenses WHERE category='RollbackTest'")
    rows = cur.fetchall()
    conn2.close()
    tc("TC-INTG-04", "Transaction rollback - record not persisted", len(rows) == 0, f"Found {len(rows)} records after rollback")
except Exception as e:
    tc("TC-INTG-04", "Transaction rollback", False, str(e))

# ─────────────────────────────────────────────
# TC-INTG-05: Data persists after reconnect
# ─────────────────────────────────────────────
try:
    conn3 = sqlite3.connect(DB_PATH)
    conn3.row_factory = sqlite3.Row
    c3 = conn3.cursor()
    c3.execute("SELECT COUNT(*) FROM expenses")
    count = c3.fetchone()[0]
    conn3.close()
    tc("TC-INTG-05", "Data persists after reconnect (expect 11)", count == 11, f"Got {count}")
except Exception as e:
    tc("TC-INTG-05", "Data persists after reconnect", False, str(e))

# ─────────────────────────────────────────────
# PRINT REPORT
# ─────────────────────────────────────────────
print("\n" + "="*80)
print(f"{'EXPENSE TRACKER DB - TEST REPORT':^80}")
print("="*80)
categories = {
    "READ": [r for r in results if r['id'].startswith('TC-READ')],
    "ADD (INSERT)": [r for r in results if r['id'].startswith('TC-ADD')],
    "UPDATE": [r for r in results if r['id'].startswith('TC-UPD')],
    "DELETE": [r for r in results if r['id'].startswith('TC-DEL')],
    "AGGREGATION": [r for r in results if r['id'].startswith('TC-AGG')],
    "SEARCH": [r for r in results if r['id'].startswith('TC-SRCH')],
    "INTEGRITY": [r for r in results if r['id'].startswith('TC-INTG')],
}
total_pass = sum(1 for r in results if r['status'] == 'PASS')
total_fail = sum(1 for r in results if r['status'] == 'FAIL')
for cat, tests in categories.items():
    print(f"\n[{cat}]")
    print(f"  {'TC-ID':<14} {'TEST NAME':<52} {'STATUS'}")
    print(f"  {'-'*14} {'-'*52} {'-'*6}")
    for r in tests:
        mark = "PASS" if r['status'] == 'PASS' else "FAIL"
        print(f"  {r['id']:<14} {r['name']:<52} {mark}")
        if r['status'] == 'FAIL' and r['reason']:
            print(f"  {'':14} Reason: {r['reason']}")
print("\n" + "="*80)
print(f"  TOTAL: {len(results)} | PASS: {total_pass} | FAIL: {total_fail}")
print("="*80)
conn.close()
