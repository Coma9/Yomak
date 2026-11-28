"""Daywell's offline data model. Money is stored as integer hundredths."""
import calendar
import json
import sqlite3
from datetime import date, datetime
from decimal import Decimal, InvalidOperation


def day(value):
    try:
        return date.fromisoformat(str(value)).isoformat()
    except (ValueError, TypeError):
        raise ValueError("اختار تاريخ صحيح.")


def text(value, name="العنوان", limit=160):
    value = str(value).strip()
    if not value or len(value) > limit:
        raise ValueError(f"{name}: اكتب من حرف واحد لحد {limit} حرف.")
    return value


def number(value, positive=False):
    try:
        n = Decimal(str(value).strip().replace("٫", ".").replace("٬", ""))
        if not n.is_finite() or n < 0 or n > Decimal("999999999999") or (positive and n == 0):
            raise ValueError()
        return n
    except (InvalidOperation, ValueError):
        raise ValueError("اكتب رقم صحيح أكبر من صفر." if positive else "اكتب رقم صحيح، صفر أو أكتر.")


def money(value):
    n = number(value, positive=True)
    if n * 100 != (n * 100).to_integral_value():
        raise ValueError("استخدم رقمين بالكتير بعد العلامة العشرية.")
    return int(n * 100)


SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tasks (
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, day TEXT NOT NULL, time TEXT NOT NULL,
 priority TEXT NOT NULL, notes TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0 CHECK(done IN (0,1)));
CREATE TABLE IF NOT EXISTS transactions (
 id INTEGER PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('Income','Expense')),
 label TEXT NOT NULL, cents INTEGER NOT NULL CHECK(cents>0), category TEXT NOT NULL, day TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS goals (
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, target TEXT NOT NULL, current TEXT NOT NULL,
 unit TEXT NOT NULL, due TEXT NOT NULL, notes TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS salary (
 id INTEGER PRIMARY KEY CHECK(id=1), cents INTEGER NOT NULL CHECK(cents>0), first_day TEXT NOT NULL,
 label TEXT NOT NULL, enabled INTEGER NOT NULL CHECK(enabled IN (0,1)));
CREATE TABLE IF NOT EXISTS salary_runs (month TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS favorites (id INTEGER PRIMARY KEY CHECK(id>=0 AND id<20));
"""
TABLES = {
    "settings": ["key", "value"],
    "tasks": ["id", "title", "day", "time", "priority", "notes", "done"],
    "transactions": ["id", "kind", "label", "cents", "category", "day"],
    "goals": ["id", "title", "target", "current", "unit", "due", "notes"],
    "salary": ["id", "cents", "first_day", "label", "enabled"],
    "salary_runs": ["month"],
    "favorites": ["id"],
}


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def rows(self, query, args=()):
        return [dict(r) for r in self.db.execute(query, args)]

    def setting(self, key, default=""):
        r = self.db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return r[0] if r else default

    def set_currency(self, currency):
        currency = text(currency, "العملة", 8)
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO settings VALUES ('currency',?)", (currency,))

    def put(self, table, values, row_id=None):
        assert table in ("tasks", "transactions", "goals")
        with self.db:
            if row_id:
                self.db.execute(f"UPDATE {table} SET " + ",".join(k+"=?" for k in values) + " WHERE id=?", (*values.values(), row_id))
                return row_id
            cur = self.db.execute(f"INSERT INTO {table} (" + ",".join(values) + ") VALUES (" + ",".join("?" for _ in values) + ")", tuple(values.values()))
            return cur.lastrowid

    def task(self, title, when, at, priority, notes="", done=0, row_id=None):
        title = text(title)
        when = day(when)
        if at:
            try:
                at = datetime.strptime(at, "%H:%M").strftime("%H:%M")
            except ValueError:
                raise ValueError("اكتب الوقت بالشكل ده: 09:30.")
        if priority not in ("Normal", "High", "Low"):
            raise ValueError("اختار الأولوية.")
        if done not in (0, 1):
            raise ValueError("حالة المهمة مش صحيحة.")
        return self.put("tasks", dict(title=title, day=when, time=at, priority=priority, notes=str(notes)[:2000], done=done), row_id)

    def transaction(self, kind, label, amount, category, when, row_id=None):
        if kind not in ("Income", "Expense"):
            raise ValueError("اختار دخل أو مصروف.")
        return self.put("transactions", dict(kind=kind, label=text(label, "الوصف"), cents=money(amount), category=text(category, "التصنيف", 50), day=day(when)), row_id)

    def goal(self, title, target, current, unit, due, notes="", row_id=None):
        target, current = number(target, True), number(current)
        return self.put("goals", dict(title=text(title), target=str(target), current=str(current), unit=text(unit, "الوحدة", 40), due=day(due) if due else "", notes=str(notes)[:2000]), row_id)

    def delete(self, table, row_id):
        assert table in ("tasks", "transactions", "goals")
        with self.db:
            self.db.execute(f"DELETE FROM {table} WHERE id=?", (row_id,))

    def toggle_task(self, row_id):
        with self.db:
            self.db.execute("UPDATE tasks SET done=1-done WHERE id=?", (row_id,))

    def tasks(self, when):
        return self.rows("SELECT * FROM tasks WHERE day=? ORDER BY done, CASE WHEN time='' THEN 1 ELSE 0 END, time, id", (day(when),))

    def totals(self, month):
        r = self.db.execute("SELECT COALESCE(SUM(CASE WHEN kind='Income' THEN cents ELSE 0 END),0), COALESCE(SUM(CASE WHEN kind='Expense' THEN cents ELSE 0 END),0) FROM transactions WHERE substr(day,1,7)=?", (month,)).fetchone()
        return r[0], r[1]

    def salary(self):
        r = self.rows("SELECT * FROM salary WHERE id=1")
        return r[0] if r else None

    def save_salary(self, amount, first_day, label, enabled=True):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO salary VALUES (1,?,?,?,?)", (money(amount), day(first_day), text(label, "اسم المرتب"), int(enabled)))

    def post_salary(self, today=None):
        today = today or date.today()
        salary = self.salary()
        if not salary or not salary["enabled"]:
            return 0
        start = date.fromisoformat(salary["first_day"])
        y, m, count = start.year, start.month, 0
        with self.db:
            while (y, m) <= (today.year, today.month):
                payday = date(y, m, min(start.day, calendar.monthrange(y, m)[1]))
                key = payday.strftime("%Y-%m")
                if payday <= today:
                    result = self.db.execute("INSERT OR IGNORE INTO salary_runs VALUES (?)", (key,))
                    if result.rowcount:
                        self.db.execute("INSERT INTO transactions (kind,label,cents,category,day) VALUES ('Income',?,?,'Salary',?)", (salary["label"], salary["cents"], payday.isoformat()))
                        count += 1
                y, m = (y+1, 1) if m == 12 else (y, m+1)
        return count

    def favorite(self, quote_id):
        with self.db:
            if self.db.execute("SELECT 1 FROM favorites WHERE id=?", (quote_id,)).fetchone():
                self.db.execute("DELETE FROM favorites WHERE id=?", (quote_id,))
            else:
                self.db.execute("INSERT INTO favorites VALUES (?)", (quote_id,))

    def backup(self):
        return json.dumps({"app":"Daywell", "version":1, "created":datetime.now().isoformat(), "tables":{t:self.rows(f"SELECT * FROM {t}") for t in TABLES}}, ensure_ascii=False, indent=2)

    def restore(self, raw):
        """Validate a backup in an isolated DB before changing any live data."""
        if len(raw) > 5_000_000:
            raise ValueError("النسخة كبيرة زيادة. الحد الأقصى ٥ ميجا.")
        temp = Store(":memory:")
        try:
            obj = json.loads(raw)
            if obj.get("app") != "Daywell" or obj.get("version") != 1 or set(obj["tables"]) != set(TABLES):
                raise ValueError()
            data = obj["tables"]
            for table, cols in TABLES.items():
                if not isinstance(data[table], list) or len(data[table]) > 10000:
                    raise ValueError()
                for r in data[table]:
                    if set(r) != set(cols):
                        raise ValueError()
                    for k,v in r.items():
                        if k in ("id","cents","done","enabled"):
                            if type(v) is not int or v < 0:
                                raise ValueError()
                        elif not isinstance(v, str) or len(v) > 2000:
                            raise ValueError()
                    if table == "tasks":
                        temp.task(r["title"], r["day"], r["time"], r["priority"], r["notes"], r["done"])
                    elif table == "transactions":
                        temp.transaction(r["kind"], r["label"], Decimal(r["cents"])/100, r["category"], r["day"])
                    elif table == "goals":
                        temp.goal(r["title"], r["target"], r["current"], r["unit"], r["due"], r["notes"])
                    elif table == "salary":
                        if r["id"] != 1 or r["enabled"] not in (0,1): raise ValueError()
                        temp.save_salary(Decimal(r["cents"])/100, r["first_day"], r["label"], r["enabled"])
                    elif table == "settings":
                        if r["key"] != "currency": raise ValueError()
                        text(r["value"], "العملة", 8)
                    elif table == "salary_runs":
                        day(r["month"] + "-01")
            # Check constraints and duplicate IDs independently of the live DB.
            with temp.db:
                for table, cols in TABLES.items():
                    temp.db.execute(f"DELETE FROM {table}")
                    temp.db.executemany(f"INSERT INTO {table} VALUES (" + ",".join("?" for _ in cols) + ")", [tuple(r[k] for k in cols) for r in data[table]])
            with self.db:
                for table, cols in TABLES.items():
                    self.db.execute(f"DELETE FROM {table}")
                    self.db.executemany(f"INSERT INTO {table} VALUES (" + ",".join("?" for _ in cols) + ")", [tuple(r[k] for k in cols) for r in data[table]])
        except (ValueError, KeyError, TypeError, AttributeError, sqlite3.Error):
            raise ValueError("دي مش نسخة احتياطية صالحة لتطبيق يومك. بياناتك الحالية زي ما هي.")
        finally:
            temp.db.close()
