# يومك — Yomak 1.0

Simple app to organize your day, your cash and goals

[![Build APK](https://github.com/Coma9/Yomak/actions/workflows/build.yml/badge.svg)](https://github.com/Coma9/Yomak/actions/workflows/build.yml)

تطبيق أندرويد أصلي بالمصري، من اليمين للشمال. واجهاته ومنطقه مكتوبين ببايثون باستخدام Chaquopy، مع ملف Java صغير لدورة حياة أندرويد واختيار ملفات النسخ الاحتياطي. مش محتاج متصفح أو اتصال بالإنترنت.

## الاستخدام

- **يومي:** ضيف خطط ومواعيد، اختار التاريخ والوقت والأولوية، علّم على اللي خلصته، وعدّل أو امسح أي خطة.
- **فلوسي:** سجّل الدخل والمصاريف، وشوف إجمالي الشهر والتصنيفات. الجنيه المصري هو الافتراضي؛ تقدر تغيّر اسم العملة من الإعدادات. تغيير الاسم مش بيحوّل قيمة المبالغ.
- **المرتب الشهري:** حدّد المبلغ وأول يوم قبض. المستحق بيتسجّل عند فتح التطبيق، مرة واحدة لكل شهر. لو يوم القبض مش موجود في شهر قصير، بنستخدم آخر يوم فيه. إيقاف التسجيل التلقائي بيوقف الشهور الجاية؛ السجل القديم بيفضل موجود.
- **أهدافي:** حدّد هدف قابل للقياس، والوحدة والميعاد الاختياري، وحدّث إجمالي تقدّمك.
- **إلهام:** مقولات أصلية بالمصري ونصيحة بتتغير كل يوم، مع حفظ المقولات اللي بتحبها.
- **الإعدادات:** احفظ نسخة JSON من بياناتك في مكان تختاره، أو استرجع نسخة. الاسترجاع بيستبدل البيانات الموجودة بعد تأكيدك.

البيانات محفوظة على الموبايل باستخدام SQLite. احفظ نسخة احتياطية قبل تغيير الموبايل أو مسح التطبيق. مفيش مزامنة سحابية أو تنبيهات للمواعيد في الإصدار ده.

## تثبيت APK

1. نزّل ملف `Yomak-1.0-ar-EG.apk` على موبايل أندرويد 7 أو أحدث.
2. افتح الملف. لو أندرويد طلب، فعّل السماح بالتثبيت من المصدر ده للمتصفح أو مدير الملفات.
3. دوس **تثبيت**، وبعدها افتح **يومك**.

النسخة موقّعة للتثبيت المباشر، ومش منشورة على Google Play. بتدعم ARM64 وARMv7 وx86_64. ملف الاختبارات مش مطلوب للتثبيت.

## البناء من GitHub من غير تثبيت أدوات

1. افتح تبويب **Actions** في المستودع.
2. اختار **Build APK**، وبعدها **Run workflow** على فرع `main`.
3. لو عايز تختبر الواجهة على محاكي، فعّل **Run Android UI tests**.
4. لما التشغيل ينجح، افتحه وانزل لقسم **Artifacts**، ونزّل **Yomak-debug.apk**.

البناء كمان بيشتغل تلقائيًا عند التعديل على `main` وفتح Pull Request. ملف APK التجريبي اسمه على الموبايل **يومك (تجربة)**، وبيتثبت جنب النسخة الأساسية ببيانات مستقلة. لو عايز تنقل بياناتك، استخدم تصدير واسترجاع JSON من الإعدادات. مفتاح توقيع Debug ممكن يختلف بين تشغيلات GitHub؛ لو تحديث النسخة التجريبية اترفض، احفظ بيانات التجربة وبعدها امسحها وثبّت الجديدة.

لنسخة موقّعة للتحديث فوق النسخة الأساسية، استخدم **Signed release APK** بعد إعداد أسرار التوقيع. التفاصيل في [دليل البناء](docs/BUILD.md).

## التعديل وإضافة خصائص

افتح **Issues** للإبلاغ عن مشكلة أو اقتراح خاصية، و**Pull requests** لمراجعة التغييرات. شوف [دليل المساهمة وخريطة الكود](CONTRIBUTING.md).

### تشغيل الاختبارات محليًا

Python 3.11، من غير مكتبات إضافية:

```sh
python -m unittest discover -s tests -v
```

### بناء APK محليًا

ثبّت JDK 17 وPython 3.11 وAndroid SDK 35، وعرّف `ANDROID_HOME` أو `sdk.dir` في `local.properties`، وبعدها:

```sh
./gradlew :app:assembleDebug
```

على Windows استخدم `gradlew.bat`. Chaquopy بيكتشف Python من `PATH`، وتقدر تحدده يدويًا بمتغير `DAYWELL_BUILD_PYTHON`. تفاصيل البيئة والتوقيع في [دليل البناء](docs/BUILD.md).

## Source layout

- `app/src/main/python/daywell.py`: native Android UI and all application interactions.
- `app/src/main/python/model.py`: SQLite storage, validation, exact money, salary recurrence and atomic backup restore.
- `app/src/main/python/language.py`: Egyptian Arabic localization.
- `app/src/main/python/inspiration.py`: original Egyptian Arabic reflections and tips.
- `app/src/main/java/app/daywell/personal/MainActivity.java`: Android lifecycle, RTL locale, safe area insets and document picker bridge.

Python integration follows the [official Chaquopy documentation](https://chaquo.com/chaquopy/doc/current/android.html).

## معاينة

<img src="docs/preview.png" alt="شاشة يومك بالعربي من اليمين للشمال" width="320">

## التحقق

الإصدار الأصلي 1.0 اتختبر يوم 2026-11-28: نجحت 8 اختبارات Python واختبار واجهة شامل على محاكي Android 11. اتراجع توقيع APK ومحاذاة ZIP لـ16 KB، واتثبتت نسخة الإصدار واتفتحت على المحاكي. جهاز موبايل فعلي ما اتختبرش.

ملفات GitHub Actions بتعيد اختبارات Python وبناء APK، واختبار الواجهة متاح اختياريًا عند التشغيل اليدوي. نجاح تشغيل معيّن بيتحدد من نتيجته في Actions.
