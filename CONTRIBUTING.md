# التعديل على يومك

1. افتح Issue لو فيه مشكلة أو خاصية عايز تضيفها.
2. اعمل فرع للتعديل، وخلي كل تغيير له هدف واضح.
3. الواجهة تفضل بالمصري وRTL؛ جرّب النص العربي والأرقام في نفس السطر.
4. شغّل `python tests/test_model.py`، وبعدها `./gradlew :app:assembleDebug`.
5. لو عدّلت التفاعل مع الواجهة، شغّل اختبار أندرويد من Actions مع اختيار **Run Android UI tests**، أو محليًا باستخدام `./gradlew :app:connectedDebugAndroidTest`.
6. افتح Pull Request واشرح السلوك قبل وبعد التعديل والاختبارات اللي عملتها.

## أماكن التعديل

| عايز تغيّر إيه؟ | الملف |
| --- | --- |
| الشاشات والأزرار والنماذج | `app/src/main/python/daywell.py` |
| حفظ البيانات وحسابات الفلوس والمرتب والأهداف | `app/src/main/python/model.py` |
| الكلمات والأرقام بالمصري | `app/src/main/python/language.py` |
| النصايح والمقولات | `app/src/main/python/inspiration.py` |
| صلاحيات أندرويد ودورة الحياة والنسخ الاحتياطي | `app/src/main/java/app/daywell/personal/MainActivity.java` |
| نسخة التطبيق وإعدادات البناء | `app/build.gradle` |
| اختبارات البيانات | `tests/test_model.py` |
| اختبار الواجهة | `app/src/androidTest/java/app/daywell/personal/DaywellTest.java` |

المبالغ متخزنة بقروش صحيحة لتجنّب أخطاء الكسور. لو غيّرت قاعدة البيانات، حافظ على البيانات الحالية وملفات النسخ الاحتياطي القديمة، وضيف اختبار للحالة الجديدة.

قبل إصدار تحديث: زوّد `versionCode` وعدّل `versionName` في `app/build.gradle`. استخدم نفس مفتاح التوقيع عشان النسخة الجديدة تحدّث النسخة المثبتة. ما تضيفش مفاتيح أو كلمات سر أو بيانات مستخدمين للمستودع.
