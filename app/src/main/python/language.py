"""Egyptian Arabic presentation; stable database codes remain independent."""
MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
DAYS = ['الاتنين','التلات','الأربع','الخميس','الجمعة','السبت','الأحد']
STRINGS = {
'Today':'يومي', 'Money':'فلوسي', 'Goals':'أهدافي', 'Inspire':'إلهام',
'Settings':'الإعدادات', 'Normal':'عادية', 'High':'عالية', 'Low':'بسيطة',
'Income':'دخل', 'Expense':'مصروف', 'Food':'أكل وشرب', 'Transport':'مواصلات',
'Home':'البيت', 'Bills':'فواتير', 'Shopping':'تسوق', 'Health':'صحة',
'Learning':'تعلّم', 'Leisure':'فسح وترفيه', 'Salary':'مرتب', 'Other':'حاجات تانية',
'Make room for today.':'يومك يستاهل ترتيب.',
'A little structure. A little more breathing room.':'رتّب وقتك، وسيب لنفسك مساحة تتنفس.',
'YOUR DAILY FOCUS':'خطوة بخطوة النهارده',
'One small step is still a step forward.':'كل خطوة صغيرة بتفرّق.',
'+  Add a plan':'+  ضيف خطة ليومك', 'Back to today':'ارجع للنهارده',
'Your schedule':'مواعيدك وخططك',
"Tap a plan to edit it. Check it off when you're done.":'دوس على الخطة عشان تعدّلها، وعلّم عليها لما تخلص.',
'A little space to begin':'نبدأ بحاجة بسيطة',
'Add a task, a meeting, or a moment for yourself.':'ضيف مهمة، ميعاد، أو وقت ليك إنت.',
'A THOUGHT FOR TODAY':'كلمة ليك النهارده',
'Know where it goes.':'خليك عارف فلوسك بتروح فين.',
'Your income, spending, and the space between.':'دخلك ومصاريفك والباقي منهم، في مكان واحد.',
'MONTHLY BALANCE':'صافي الشهر', 'Recorded income minus expenses':'الدخل اللي سجّلته ناقص المصاريف',
'INCOME':'الدخل', 'EXPENSES':'المصاريف',
'+  Add income or expense':'+  سجّل دخل أو مصروف',
'Manage monthly salary':'ظبّط المرتب الشهري', 'Spending by category':'المصاريف حسب النوع',
'Transactions':'حركة فلوسك', 'Tap any entry to edit or delete it.':'دوس على أي حركة عشان تعدّلها أو تمسحها.',
'Start with one entry':'ابدأ بأول حركة',
'Record your salary, a coffee, or your next purchase. Your monthly picture will grow from there.':'سجّل مرتبك، قهوتك، أو حاجة اشتريتها. ومع الوقت هتشوف صورة أوضح للشهر.',
'Small steps. Real progress.':'خطوات صغيرة، وفرق كبير.',
'Keep what matters in sight.':'خلّي اللي يهمك دايمًا قدام عينك.',
'Progress is something you practice.':'كل مرة بتحاول فيها، بتتقدّم.',
'+  Set a goal':'+  حط هدف جديد', 'Give a dream a direction':'خلّي حلمك يبقى هدف',
'Set a target, choose a unit, and track your progress. Try books read, days practiced, or savings.':'حدّد رقم عايز توصله وتابع تقدّمك. ممكن كتب تقراها، أيام تتمرّن فيها، أو مبلغ تحوشه.',
'Update progress':'حدّث تقدّمك', 'Edit goal':'عدّل الهدف',
'A moment for yourself.':'خد لحظة لنفسك.', 'A fresh perspective for an ordinary day.':'كلمة بسيطة ممكن تغيّر شكل يومك.',
'THE DAILY REFLECTION':'كلمة تستاهل تفكّر فيها', 'An original Daywell thought':'كلمات من يومك',
'Another perspective':'كلمة تانية', 'One thing to try today':'حاجة تجرّبها النهارده',
'Saved thoughts':'كلمات حبيتها', 'Keep the words you want to return to.':'احفظ الكلام اللي حابب ترجع له.',
'Remove from saved':'شيلها من المحفوظات', 'Cancel':'إلغاء', 'Save':'احفظ', 'Delete entry':'امسح',
'Delete this entry?':'تمسح الحركة دي؟', 'This removes this entry from your phone.':'كده هتتمسح من بياناتك على الموبايل.',
'Edit plan':'عدّل الخطة', 'Add a plan':'ضيف خطة', 'What is the plan?':'ناوي تعمل إيه؟',
'Date':'التاريخ', 'Time (optional)':'الوقت (اختياري)', 'Anytime':'في أي وقت',
'Make it anytime':'خليها في أي وقت', 'Priority':'الأولوية', 'Notes (optional)':'ملاحظات (اختياري)',
'Edit transaction':'عدّل الحركة', 'Add a transaction':'سجّل حركة جديدة',
'Type':'نوع الحركة', 'Description':'الوصف', 'Category':'التصنيف',
'Monthly salary':'المرتب الشهري',
'Due salary is added when you open Daywell. Short months use the last day. Each month is recorded once; editing or deleting a posted payment does not add it again.':'المرتب المستحق بيتسجّل لما تفتح يومك. لو يوم القبض مش موجود في الشهر، بنستخدم آخر يوم. كل شهر بيتسجّل مرة واحدة، حتى لو عدّلت الحركة أو مسحتها.',
'Salary name':'اسم المرتب', 'First payday / monthly day':'أول يوم قبض / يوم القبض كل شهر',
'Changes affect months that have not yet been recorded. Earlier payments stay in your transaction history.':'التغيير بيطبّق على الشهور اللي لسه متسجّلتش. المرتبات القديمة بتفضل في السجل.',
'Set a goal':'حط هدف', 'Goal':'الهدف', 'Target amount':'الرقم اللي عايز توصله',
'Progress so far':'وصلت لفين لحد دلوقتي؟', 'Unit (books, days, USD…)':'الوحدة (كتب، أيام، جنيه...)',
'Target date (optional)':'عايز توصله إمتى؟ (اختياري)', 'No target date':'من غير ميعاد محدد',
'Clear target date':'شيل الميعاد', 'Why this matters (optional)':'ليه الهدف ده مهم ليك؟ (اختياري)',
'New total progress':'إجمالي اللي وصلت له دلوقتي',
'Your Daywell':'يومك على مزاجك', 'Made for your everyday.':'معاك في تفاصيل يومك.',
'Currency label (for example USD, EUR, EGP)':'اسم العملة (زي ج.م، ريال، USD)',
'Changing this label does not convert existing amounts. All amounts use up to two decimal places.':'تغيير اسم العملة مش بيحوّل قيمة المبالغ القديمة. المبالغ فيها لحد رقمين بعد العلامة العشرية.',
'Export backup':'احفظ نسخة احتياطية', 'Restore backup':'رجّع نسخة احتياطية',
'Save a backup before changing phones or uninstalling. Backup files include your entries; keep them somewhere private. Restoring replaces all current entries.':'احفظ نسخة قبل ما تغيّر موبايلك أو تمسح التطبيق. النسخة فيها بياناتك، فاحفظها في مكان خاص. استرجاع نسخة بيستبدل كل البيانات الموجودة.',
'Replace your current data?':'تستبدل بياناتك الحالية؟',
'This backup will replace all your plans, money entries, goals, and saved thoughts. Export your current data first if you want to keep it.':'النسخة دي هتحل محل خططك وحركة فلوسك وأهدافك والكلمات المحفوظة. احفظ نسخة من بياناتك الحالية الأول لو عايز تحتفظ بيها.',
}

def tr(value):
    return STRINGS.get(str(value), str(value))

def display(value):
    return tr(value).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))

def date_label(d):
    return f'{DAYS[d.weekday()]}، {d.day} {MONTHS[d.month-1]} {d.year}'
