"""Native Android views and interactions, constructed in Python with Chaquopy."""
from datetime import date, timedelta
from decimal import Decimal
import os
from java import dynamic_proxy, jfloat
from android.app import AlertDialog, DatePickerDialog, TimePickerDialog
from android.content import DialogInterface
from android.content.res import ColorStateList
from android.graphics import Color, Typeface
from android.graphics.drawable import GradientDrawable
from android.view import Gravity, View
from android.widget import LinearLayout, TextView, Button, ScrollView, EditText, CheckBox, ProgressBar, Toast
from model import Store, number
from inspiration import QUOTES, TIPS
from language import tr, display, date_label, MONTHS

BG = "#F5F4EE"
INK = "#183C34"
MUTED = "#6D7B73"
GREEN = "#27624C"
PALE = "#E2ECDC"
WHITE = "#FFFFFF"
ORANGE = "#A85532"
LINE = "#DDE3D8"


class Click(dynamic_proxy(View.OnClickListener)):
    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def onClick(self, view):
        self.fn()


class DialogClick(dynamic_proxy(DialogInterface.OnClickListener)):
    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def onClick(self, dialog, which):
        self.fn()


class DateChosen(dynamic_proxy(DatePickerDialog.OnDateSetListener)):
    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def onDateSet(self, view, year, month, day):
        self.fn(date(year, month+1, day))


class TimeChosen(dynamic_proxy(TimePickerDialog.OnTimeSetListener)):
    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def onTimeSet(self, view, hour, minute):
        self.fn(f"{hour:02}:{minute:02}")


def create(activity):
    return Daywell(activity)


class Daywell:
    def __init__(self, activity):
        self.a = activity
        self.density = activity.getResources().getDisplayMetrics().density
        self.store = Store(os.path.join(str(activity.getFilesDir().getAbsolutePath()), "daywell.sqlite3"))
        if not self.store.setting("currency"):
            self.store.set_currency("ج.م")
        self.page = "Today"
        self.selected_day = date.today()
        self.month = date.today().replace(day=1)
        self.quote = date.today().toordinal() % len(QUOTES)
        self.last_today = date.today()
        self.render()

    def dp(self, n):
        return int(n*self.density+0.5)

    def bg(self, color, radius=18, border=False):
        b = GradientDrawable()
        b.setColor(Color.parseColor(color))
        b.setCornerRadius(float(self.dp(radius)))
        if border:
            b.setStroke(self.dp(1), Color.parseColor(LINE))
        return b

    def box(self, horizontal=False, pad=0):
        v = LinearLayout(self.a)
        v.setOrientation(0 if horizontal else 1)
        v.setLayoutDirection(View.LAYOUT_DIRECTION_RTL)
        v.setPadding(*([self.dp(pad)]*4))
        if horizontal:
            v.setGravity(Gravity.CENTER_VERTICAL)
        return v

    def add(self, parent, child, width=-1, height=-2, weight=0, top=0, bottom=0):
        lp = LinearLayout.LayoutParams(width if width < 0 else self.dp(width), height if height < 0 else self.dp(height), jfloat(weight))
        lp.setMargins(0,self.dp(top),0,self.dp(bottom))
        parent.addView(child,lp)
        return child

    def label(self, value, size=16, color=INK, bold=False):
        v = TextView(self.a)
        v.setText(display(value))
        v.setTextSize(float(size))
        v.setTextDirection(View.TEXT_DIRECTION_FIRST_STRONG_RTL)
        v.setTextColor(Color.parseColor(color))
        v.setTypeface(Typeface.create("sans-serif-medium" if bold else "sans-serif", Typeface.NORMAL))
        v.setLineSpacing(float(self.dp(3)),1.0)
        return v

    def button(self, value, fn, primary=False, small=False):
        v = Button(self.a)
        v.setText(display(value))
        v.setTextSize(float(13 if small else 15))
        v.setAllCaps(False)
        v.setTextColor(Color.parseColor(WHITE if primary else GREEN))
        v.setBackground(self.bg(GREEN if primary else PALE,12))
        v.setMinHeight(self.dp(48))
        v.setMinimumHeight(self.dp(48))
        v.setPadding(self.dp(12),self.dp(6),self.dp(12),self.dp(6))
        v.setOnClickListener(Click(fn))
        return v

    def gap(self,parent,size=12):
        self.add(parent,View(self.a),height=size)

    def card(self, parent=None, color=WHITE, pad=18):
        v = self.box(pad=pad)
        v.setBackground(self.bg(color,20, color==WHITE))
        self.add(parent or self.body,v,bottom=12)
        return v

    def section(self,title,detail=""):
        self.add(self.body,self.label(title,20,bold=True),top=10,bottom=8)
        if detail:
            self.add(self.body,self.label(detail,13,MUTED),bottom=12)

    def toast(self,msg):
        Toast.makeText(self.a,str(msg),Toast.LENGTH_LONG).show()

    def cash(self,cents):
        return f"{Decimal(cents)/100:,.2f} {self.store.setting('currency','ج.م')}"

    def route(self,page):
        self.page=page
        self.render()

    def resume(self):
        now=date.today()
        if now != self.last_today:
            if self.selected_day == self.last_today: self.selected_day=now
            if self.month == self.last_today.replace(day=1): self.month=now.replace(day=1)
            self.quote=now.toordinal()%len(QUOTES)
            self.last_today=now
        self.render()

    def close(self):
        self.store.db.close()

    def back(self):
        if self.page != "Today":
            self.route("Today")
            return True
        return False

    def render(self):
        self.store.post_salary()
        root=self.box()
        root.setBackgroundColor(Color.parseColor(BG))
        head=self.box(True,16)
        mark=self.label("◒  يومك",22,bold=True)
        mark.setLetterSpacing(0.0)
        self.add(head,mark,0,weight=1)
        self.add(head,self.button("Settings",self.settings,small=True),96,44)
        self.add(root,head)
        scroll=ScrollView(self.a)
        scroll.setFillViewport(True)
        scroll.setClipToPadding(False)
        self.body=self.box(pad=20)
        scroll.addView(self.body)
        self.add(root,scroll,height=0,weight=1)
        {"Today":self.today_screen,"Money":self.money_screen,"Goals":self.goals_screen,"Inspire":self.inspire_screen}[self.page]()
        nav=self.box(True,10)
        nav.setBackgroundColor(Color.parseColor(WHITE))
        for page in ("Today","Money","Goals","Inspire"):
            b=self.button(page,lambda p=page:self.route(p),primary=page==self.page,small=True)
            if page!=self.page: b.setBackground(self.bg(WHITE,12))
            b.setContentDescription(tr(page) + ("، الصفحة الحالية" if page==self.page else ""))
            self.add(nav,b,0,52,weight=1)
        self.add(root,nav)
        self.a.mount(root)

    def title(self,title,subtitle):
        self.add(self.body,self.label(title,32,bold=True),bottom=4)
        self.add(self.body,self.label(subtitle,14,MUTED),bottom=20)

    def pick_date(self,selected,fn):
        DatePickerDialog(self.a,DateChosen(fn),selected.year,selected.month-1,selected.day).show()

    def date_nav(self,value,previous,next_,choose):
        row=self.box(True)
        self.add(row,self.button("›",previous),48,48)
        center=self.button(value,choose,small=True)
        center.setBackground(self.bg(BG,0))
        self.add(row,center,0,48,weight=1)
        self.add(row,self.button("‹",next_),48,48)
        self.add(self.body,row,bottom=16)

    def change_day(self,d):
        self.selected_day=d
        self.render()

    def today_screen(self):
        self.title("Make room for today.","A little structure. A little more breathing room.")
        self.date_nav(date_label(self.selected_day),lambda:self.change_day(self.selected_day-timedelta(days=1)),lambda:self.change_day(self.selected_day+timedelta(days=1)),lambda:self.pick_date(self.selected_day,self.change_day))
        tasks=self.store.tasks(self.selected_day.isoformat())
        done=sum(t['done'] for t in tasks)
        hero=self.card(color=INK)
        self.add(hero,self.label("YOUR DAILY FOCUS",11,"#BFD6C3",True))
        self.add(hero,self.label(f"خلصت {done} من {len(tasks)} خطط",23,WHITE,True),top=8)
        self.add(hero,self.label("One small step is still a step forward.",13,"#C8DDD0"),top=6)
        self.progress(hero,done,len(tasks),True)
        self.add(self.body,self.button("+  Add a plan",lambda:self.task_form(),True),bottom=16)
        if self.selected_day != date.today():
            self.add(self.body,self.button("Back to today",lambda:self.change_day(date.today()),small=True),bottom=12)
        self.section("Your schedule","Tap a plan to edit it. Check it off when you're done.")
        if not tasks:
            c=self.card()
            self.add(c,self.label("A little space to begin",19,bold=True))
            self.add(c,self.label("Add a task, a meeting, or a moment for yourself.",14,MUTED),top=8)
        for t in tasks:
            c=self.card(pad=14)
            row=self.box(True)
            check=CheckBox(self.a)
            check.setChecked(bool(t['done']))
            check.setButtonTintList(ColorStateList.valueOf(Color.parseColor(GREEN)))
            check.setContentDescription(("لسه مخلصتش: " if t['done'] else "خلصت: ")+t['title'])
            check.setOnClickListener(Click(lambda i=t['id']:self.toggle_task(i)))
            self.add(row,check,48,48)
            col=self.box()
            self.add(col,self.label(t['title'],17,MUTED if t['done'] else INK,True))
            sub=(t['time'] or "في أي وقت") + "  ·  أولوية " + tr(t['priority'])
            self.add(col,self.label(sub,12,MUTED),top=3)
            col.setOnClickListener(Click(lambda item=t:self.task_form(item)))
            self.add(row,col,0,weight=1)
            self.add(c,row)
            if t['notes']: self.add(c,self.label(t['notes'],13,MUTED),top=8)
            c.setOnClickListener(Click(lambda item=t:self.task_form(item)))
        c=self.card(color=PALE)
        self.add(c,self.label("A THOUGHT FOR TODAY",11,GREEN,True))
        self.add(c,self.label(QUOTES[date.today().toordinal()%len(QUOTES)],17,INK),top=8)

    def toggle_task(self,i):
        self.store.toggle_task(i)
        self.render()

    def progress(self,parent,current,total,dark=False):
        p=ProgressBar(self.a,None,16842872)
        p.setMax(1000)
        p.setProgress(int(min(1,float(current)/float(total))*1000) if total else 0)
        p.setProgressTintList(ColorStateList.valueOf(Color.parseColor("#B9D88A" if dark else GREEN)))
        p.setProgressBackgroundTintList(ColorStateList.valueOf(Color.parseColor("#48685B" if dark else PALE)))
        self.add(parent,p,height=8,top=16,bottom=4)

    def shift_month(self,n):
        y,m=divmod(self.month.year*12+self.month.month-1+n,12)
        self.month=date(y,m+1,1)
        self.render()

    def set_month(self,d):
        self.month=d.replace(day=1)
        self.render()

    def money_screen(self):
        self.title("Know where it goes.","Your income, spending, and the space between.")
        self.date_nav(MONTHS[self.month.month-1]+" "+str(self.month.year),lambda:self.shift_month(-1),lambda:self.shift_month(1),lambda:self.pick_date(self.month,self.set_month))
        month=self.month.strftime("%Y-%m")
        income,expense=self.store.totals(month)
        c=self.card(color=INK)
        self.add(c,self.label("MONTHLY BALANCE",11,"#BFD6C3",True))
        self.add(c,self.label(self.cash(income-expense),28,WHITE,True),top=8)
        self.add(c,self.label("Recorded income minus expenses",12,"#C8DDD0"),top=6)
        row=self.box(True)
        for title,amount in [("INCOME",income),("EXPENSES",expense)]:
            col=self.box()
            self.add(col,self.label(title,10,"#BFD6C3",True))
            self.add(col,self.label(self.cash(amount),16,WHITE,True),top=6)
            self.add(row,col,0,weight=1)
        self.add(c,row,top=24)
        self.add(self.body,self.button("+  Add income or expense",lambda:self.transaction_form(),True),bottom=10)
        self.add(self.body,self.button("Manage monthly salary",self.salary_form),bottom=16)
        breakdown=self.store.rows("SELECT category,SUM(cents) total FROM transactions WHERE kind='Expense' AND substr(day,1,7)=? GROUP BY category ORDER BY total DESC",(month,))
        if breakdown:
            self.section("Spending by category")
            c=self.card()
            for r in breakdown:
                self.add(c,self.label(tr(r['category'])+"  ·  "+self.cash(r['total']),14,bold=True),top=6)
                self.progress(c,r['total'],expense)
        self.section("Transactions","Tap any entry to edit or delete it.")
        entries=self.store.rows("SELECT * FROM transactions WHERE substr(day,1,7)=? ORDER BY day DESC,id DESC",(month,))
        if not entries:
            c=self.card()
            self.add(c,self.label("Start with one entry",19,bold=True))
            self.add(c,self.label("Record your salary, a coffee, or your next purchase. Your monthly picture will grow from there.",14,MUTED),top=8)
        for e in entries:
            c=self.card(pad=16)
            self.add(c,self.label(e['label'],17,bold=True))
            self.add(c,self.label(("+ " if e['kind']=="Income" else "− ")+self.cash(e['cents']),20,GREEN if e['kind']=="Income" else ORANGE,True),top=6)
            self.add(c,self.label(f"{e['day']}  ·  {tr(e['category'])}  ·  {tr(e['kind'])}",12,MUTED),top=5)
            c.setOnClickListener(Click(lambda item=e:self.transaction_form(item)))

    def goals_screen(self):
        self.title("Small steps. Real progress.","Keep what matters in sight.")
        goals=self.store.rows("SELECT * FROM goals ORDER BY id DESC")
        complete=sum(Decimal(g['current'])>=Decimal(g['target']) for g in goals)
        c=self.card(color=PALE)
        self.add(c,self.label(f"{len(goals)-complete} شغال عليهم  ·  {complete} اتحققوا",21,bold=True))
        self.add(c,self.label("Progress is something you practice.",14,MUTED),top=6)
        self.add(self.body,self.button("+  Set a goal",lambda:self.goal_form(),True),bottom=20)
        if not goals:
            c=self.card()
            self.add(c,self.label("Give a dream a direction",19,bold=True))
            self.add(c,self.label("Set a target, choose a unit, and track your progress. Try books read, days practiced, or savings.",14,MUTED),top=8)
        for g in goals:
            current,target=Decimal(g['current']),Decimal(g['target'])
            pct=min(100,int(current/target*100))
            c=self.card()
            self.add(c,self.label(g['title'],21,bold=True))
            self.add(c,self.label(f"{current.normalize():f} / {target.normalize():f} {g['unit']}  ·  {pct}%",14,GREEN,True),top=8)
            self.progress(c,current,target)
            status="حققت هدفك.. افرح بالخطوة دي!" if current>=target else "شغال عليه"
            if g['due']:
                status += "  ·  " + ("الميعاد اللي فات: " if g['due']<date.today().isoformat() and current<target else "الهدف: ")+g['due']
            self.add(c,self.label(status,12,MUTED),top=8)
            if g['notes']: self.add(c,self.label(g['notes'],14,MUTED),top=8)
            self.add(c,self.button("Update progress",lambda item=g:self.goal_progress(item)),top=14)
            self.add(c,self.button("Edit goal",lambda item=g:self.goal_form(item),small=True),top=8)

    def inspire_screen(self):
        self.title("A moment for yourself.","A fresh perspective for an ordinary day.")
        favorites={r['id'] for r in self.store.rows("SELECT * FROM favorites")}
        c=self.card(color=INK,pad=24)
        self.add(c,self.label("THE DAILY REFLECTION",11,"#BFD6C3",True))
        self.add(c,self.label("“"+QUOTES[self.quote]+"”",28,WHITE,True),top=24,bottom=12)
        self.add(c,self.label("An original Daywell thought",12,"#BFD6C3"),top=8)
        self.add(self.body,self.button("♥  محفوظة" if self.quote in favorites else "♡  احفظ المقولة دي",lambda:self.favorite(self.quote)),bottom=10)
        self.add(self.body,self.button("Another perspective",self.next_quote),bottom=16)
        title,tip=TIPS[date.today().toordinal()%len(TIPS)]
        self.section("One thing to try today")
        c=self.card(color=PALE)
        self.add(c,self.label(title,20,bold=True))
        self.add(c,self.label(tip,16,INK),top=10)
        self.section("Saved thoughts")
        if not favorites:
            self.add(self.body,self.label("Keep the words you want to return to.",14,MUTED),bottom=12)
        for i in sorted(favorites):
            c=self.card()
            self.add(c,self.label(QUOTES[i],17))
            self.add(c,self.button("Remove from saved",lambda q=i:self.favorite(q),small=True),top=12)

    def next_quote(self):
        self.quote=(self.quote+1)%len(QUOTES)
        self.render()

    def favorite(self,i):
        self.store.favorite(i)
        self.render()

    def form(self,title):
        body=self.box(pad=20)
        scroll=ScrollView(self.a)
        scroll.addView(body)
        dialog=AlertDialog.Builder(self.a).setTitle(tr(title)).setView(scroll).setNegativeButton("إلغاء",None).create()
        return dialog,body

    def field(self,body,label,value="",numeric=False,multiline=False):
        self.add(body,self.label(label,12,MUTED,True),top=14,bottom=5)
        v=EditText(self.a)
        v.setText(str(value))
        v.setTextSize(16.0)
        v.setTextColor(Color.parseColor(INK))
        v.setHintTextColor(Color.parseColor(MUTED))
        v.setContentDescription(tr(label))
        v.setBackground(self.bg(BG,10,True))
        v.setPadding(*([self.dp(12)]*4))
        v.setSingleLine(not multiline)
        v.setInputType(8194 if numeric else (147457 if multiline else 16385))
        if multiline: v.setMinLines(2)
        self.add(body,v)
        return lambda:str(v.getText().toString()).strip()

    def choice(self,body,label,items,initial):
        state=[initial]
        self.add(body,self.label(label,12,MUTED,True),top=14,bottom=5)
        b=self.button(initial,lambda:None)
        def select(i):
            state[0]=items[i]
            b.setText(display(items[i]))
        class Choice(dynamic_proxy(DialogInterface.OnClickListener)):
            def onClick(self,dialog,which): select(which)
        b.setOnClickListener(Click(lambda:AlertDialog.Builder(self.a).setTitle(tr(label)).setItems([tr(x) for x in items],Choice()).show()))
        self.add(body,b)
        return lambda:state[0]

    def date_field(self,body,label,value,optional=False):
        state=[value]
        self.add(body,self.label(label,12,MUTED,True),top=14,bottom=5)
        b=self.button(value or "No target date",lambda:None)
        def selected(d):
            state[0]=d.isoformat()
            b.setText(display(state[0]))
        b.setOnClickListener(Click(lambda:self.pick_date(date.fromisoformat(state[0]) if state[0] else date.today(),selected)))
        self.add(body,b)
        if optional:
            def clear():
                state[0]=""
                b.setText("من غير ميعاد محدد")
            self.add(body,self.button("Clear target date",clear,small=True),top=5)
        return lambda:state[0]

    def finish_form(self,dialog,body,save,delete=None):
        err=self.label("",13,ORANGE)
        self.add(body,err,top=12)
        def commit():
            try:
                save()
            except ValueError as ex:
                err.setText(str(ex))
                return
            dialog.dismiss()
            self.render()
        self.add(body,self.button("Save",commit,True),top=6)
        if delete:
            def remove():
                def yes():
                    delete()
                    dialog.dismiss()
                    self.render()
                self.confirm("Delete this entry?","This removes this entry from your phone.",yes)
            self.add(body,self.button("Delete entry",remove),top=10)
        dialog.show()
        dialog.getWindow().getDecorView().setLayoutDirection(View.LAYOUT_DIRECTION_RTL)
        dialog.getWindow().setSoftInputMode(16)

    def confirm(self,title,message,fn):
        AlertDialog.Builder(self.a).setTitle(tr(title)).setMessage(tr(message)).setNegativeButton("إلغاء",None).setPositiveButton("تأكيد",DialogClick(fn)).show()

    def task_form(self,item=None):
        t=item or {}
        dialog,body=self.form("Edit plan" if item else "Add a plan")
        title=self.field(body,"What is the plan?",t.get('title',''))
        when=self.date_field(body,"Date",t.get('day',self.selected_day.isoformat()))
        at=[t.get('time','')]
        self.add(body,self.label("Time (optional)",12,MUTED,True),top=14,bottom=5)
        time_button=self.button(at[0] or "Anytime",lambda:None)
        def set_time(value):
            at[0]=value
            time_button.setText(display(value) if value else "في أي وقت")
        def pick():
            h,m=map(int,(at[0] or "09:00").split(":"))
            TimePickerDialog(self.a,TimeChosen(set_time),h,m,True).show()
        time_button.setOnClickListener(Click(pick))
        self.add(body,time_button)
        self.add(body,self.button("Make it anytime",lambda:set_time(""),small=True),top=5)
        priority=self.choice(body,"Priority",["Normal","High","Low"],t.get('priority','Normal'))
        notes=self.field(body,"Notes (optional)",t.get('notes',''),multiline=True)
        self.finish_form(dialog,body,lambda:self.store.task(title(),when(),at[0],priority(),notes(),t.get('done',0),t.get('id')), (lambda:self.store.delete('tasks',t['id'])) if item else None)

    def transaction_form(self,item=None):
        t=item or {}
        dialog,body=self.form("Edit transaction" if item else "Add a transaction")
        kind=self.choice(body,"Type",["Expense","Income"],t.get('kind','Expense'))
        label=self.field(body,"Description",t.get('label',''))
        amount=self.field(body,"المبلغ ("+self.store.setting('currency')+")",str(Decimal(t['cents'])/100) if item else "",True)
        category=self.choice(body,"Category",["Food","Transport","Home","Bills","Shopping","Health","Learning","Leisure","Salary","Other"],t.get('category','Other'))
        when=self.date_field(body,"Date",t.get('day',date.today().isoformat()))
        self.finish_form(dialog,body,lambda:self.store.transaction(kind(),label(),amount(),category(),when(),t.get('id')), (lambda:self.store.delete('transactions',t['id'])) if item else None)

    def salary_form(self):
        s=self.store.salary() or {}
        dialog,body=self.form("Monthly salary")
        self.add(body,self.label("Due salary is added when you open Daywell. Short months use the last day. Each month is recorded once; editing or deleting a posted payment does not add it again.",14,MUTED))
        label=self.field(body,"Salary name",s.get('label','المرتب الشهري'))
        amount=self.field(body,"المبلغ الشهري ("+self.store.setting('currency')+")",str(Decimal(s['cents'])/100) if s else '',True)
        first=self.date_field(body,"First payday / monthly day",s.get('first_day',date.today().isoformat()))
        enabled=CheckBox(self.a)
        enabled.setText("سجّل المرتب الشهري تلقائي")
        enabled.setChecked(bool(s.get('enabled',1)))
        enabled.setTextColor(Color.parseColor(INK))
        self.add(body,enabled,top=14)
        self.add(body,self.label("Changes affect months that have not yet been recorded. Earlier payments stay in your transaction history.",12,MUTED),top=8)
        self.finish_form(dialog,body,lambda:self.store.save_salary(amount(),first(),label(),enabled.isChecked()))

    def goal_form(self,item=None):
        g=item or {}
        dialog,body=self.form("Edit goal" if item else "Set a goal")
        title=self.field(body,"Goal",g.get('title',''))
        target=self.field(body,"Target amount",g.get('target',''),True)
        current=self.field(body,"Progress so far",g.get('current','0'),True)
        unit=self.field(body,"Unit (books, days, USD…)",g.get('unit',''))
        due=self.date_field(body,"Target date (optional)",g.get('due',''),True)
        notes=self.field(body,"Why this matters (optional)",g.get('notes',''),multiline=True)
        self.finish_form(dialog,body,lambda:self.store.goal(title(),target(),current(),unit(),due(),notes(),g.get('id')),(lambda:self.store.delete('goals',g['id'])) if item else None)

    def goal_progress(self,g):
        dialog,body=self.form("Update progress")
        self.add(body,self.label(g['title'],21,bold=True))
        self.add(body,self.label("الهدف: "+g['target']+" "+g['unit'],14,MUTED),top=8)
        current=self.field(body,"New total progress",g['current'],True)
        self.finish_form(dialog,body,lambda:self.store.goal(g['title'],g['target'],current(),g['unit'],g['due'],g['notes'],g['id']))

    def settings(self):
        dialog,body=self.form("Your Daywell")
        self.add(body,self.label("Made for your everyday.",23,bold=True))
        self.add(body,self.label("يومك ١.٠ · بيشتغل من غير نت\nبياناتك بتتحفظ على الموبايل ده. من غير حساب، إعلانات، أو صلاحية إنترنت.",14,MUTED),top=12)
        currency=self.field(body,"Currency label (for example USD, EUR, EGP)",self.store.setting('currency'))
        self.add(body,self.label("Changing this label does not convert existing amounts. All amounts use up to two decimal places.",12,MUTED),top=8)
        def export():
            dialog.dismiss()
            self.a.exportBackup(self.store.backup())
        def restore():
            dialog.dismiss()
            self.a.importBackup()
        self.add(body,self.button("Export backup",export),top=22)
        self.add(body,self.button("Restore backup",restore),top=10)
        self.add(body,self.label("Save a backup before changing phones or uninstalling. Backup files include your entries; keep them somewhere private. Restoring replaces all current entries.",12,MUTED),top=10)
        self.finish_form(dialog,body,lambda:self.store.set_currency(currency()))

    def backup_payload(self):
        return self.store.backup()

    def receive_backup(self,raw):
        def restore():
            try:
                self.store.restore(str(raw))
                self.render()
                self.toast("رجّعنا النسخة الاحتياطية")
            except ValueError as ex:
                self.toast(ex)
        self.confirm("Replace your current data?","This backup will replace all your plans, money entries, goals, and saved thoughts. Export your current data first if you want to keep it.",restore)
