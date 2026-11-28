# بناء يومك

## الأدوات

| الأداة | الإصدار |
| --- | --- |
| Python | 3.11 |
| JDK | 17 (أو 21 محليًا) |
| Gradle Wrapper | 8.13 |
| Android Gradle Plugin | 8.9.2 |
| Chaquopy | 17.2.0 |
| Android SDK / Build Tools | 35 / 35.0.0 |
| أقل إصدار أندرويد | 7.0 — API 24 |
| المعماريات | ARM64، ARMv7، x86_64 |

الواجهة والمنطق ببايثون، والواجهة بتستخدم عناصر أندرويد الأصلية. مش تطبيق ويب، ومش مطلوب Python منفصل على الموبايل؛ الـAPK بيضم مفسّر Python.

## GitHub Actions

### Build APK

بيشتغل مع push لفرع `main`، وكل Pull Request، وكمان يدويًا من **Actions → Build APK → Run workflow**.

بيعمل اختبارات النموذج ببايثون، وبيتحقق من صحة ملفات Python، وبيبني نسخة Debug وملف اختبار الواجهة. بعد كده بيتحقق من توقيع APK ومحاذاته، وبيرفع **Yomak-debug.apk** في **Artifacts** لمدة 14 يوم. لازم تكون مسجّل دخول GitHub عشان تنزّل الملف. هتلاقي SHA-256 في ملخص التشغيل.

اختيار **Run Android UI tests** في التشغيل اليدوي بيضيف اختبار Espresso على محاكي Android 11. الاختبار بيجرّب الخطط والمصاريف والمرتب والأهداف والمقولات وحفظ البيانات بعد إعادة إنشاء الشاشة.

معرّف النسخة التجريبية `app.daywell.personal.debug`، واسمها **يومك (تجربة)**. بتتثبت جنب النسخة الأساسية، ومش بتشاركها البيانات. مفاتيح Debug اللي بتتولد على خوادم GitHub مؤقتة؛ عشان تحديثات منتظمة بنفس الهوية، استخدم البناء الموقّع.

### Signed release APK

يتشغّل يدويًا على الفرع الافتراضي، وكمان عند تعديل ملف `.github/workflows/release.yml` على `main`، وبيستخدم بيئة GitHub اسمها `release`. ما بيشتغلش على Pull Requests.

من **Settings → Environments → release → Environment secrets**، ضيف:

| اسم السر | القيمة |
| --- | --- |
| `ANDROID_KEYSTORE_BASE64` | محتوى ملف JKS مشفّر كـBase64 في سطر واحد |
| `ANDROID_KEYSTORE_PASSWORD` | كلمة سر ملف التوقيع |
| `ANDROID_KEY_PASSWORD` | كلمة سر المفتاح |
| `ANDROID_KEY_ALIAS` | اسم المفتاح؛ المفتاح الأصلي اسمه `daywell` |

Base64 مجرد تمثيل للملف، مش تشفير يحميه. خزن القيمة في **Secrets** فقط. ملفات التوقيع الأصلية محفوظة بشكل خاص خارج المستودع؛ مش موجودة في الكود أو ملفات التحميل العامة.

بعد الإعداد، افتح **Actions → Signed release APK → Run workflow** على `main`. البناء بيتأكد من الاختبارات، ويبني نسخة الإصدار، ويراجع توقيعها ومحاذاتها. نزّل **Yomak-release.apk** من **Artifacts** خلال 30 يوم. ملف التوقيع المؤقت بيتمسح بعد التشغيل حتى لو البناء فشل. البناء ما بينشرش تلقائيًا على Google Play أو GitHub Releases.

عشان نسخة جديدة تحدّث التطبيق المثبت: استخدم نفس مفتاح التوقيع ومعرّف `app.daywell.personal`، وزوّد `versionCode` في `app/build.gradle`. لو استخدمت مفتاح مختلف، مش هتقدر تثبّتها فوق النسخة القديمة؛ احفظ بياناتك قبل إزالة التطبيق.

## البناء على جهازك

ثبّت Android Studio أو أدوات Android SDK، وثبّت Python 3.11 وJDK 17. نزّل الحزم:

```sh
sdkmanager "platforms;android-35" "build-tools;35.0.0" "platform-tools"
sdkmanager --licenses
```

عرّف `ANDROID_HOME`، أو أنشئ `local.properties` في جذر المشروع:

```properties
sdk.dir=/your/android/sdk/path
```

Chaquopy بيبحث عن Python 3.11 على `PATH`. لو محتاج تحدد مساره:

```sh
export DAYWELL_BUILD_PYTHON=/your/path/to/python3.11
```

شغّل:

```sh
python -m unittest discover -s tests -v
./gradlew --no-daemon :app:assembleDebug
```

الملف الناتج: `app/build/outputs/apk/debug/app-debug.apk`.

لاختبار الواجهة، شغّل محاكي أندرويد أو وصّل جهاز فيه USB debugging:

```sh
./gradlew :app:connectedDebugAndroidTest
```

ملفات التقرير في `app/build/reports/androidTests/connected/`.

### إصدار موقّع محليًا

عرّف المتغيرات دي في بيئة خاصة، وما تحفظهاش في المستودع:

- `DAYWELL_KEYSTORE`: المسار الكامل لملف JKS.
- `DAYWELL_STORE_PASSWORD`: كلمة سر الملف.
- `DAYWELL_KEY_PASSWORD`: كلمة سر المفتاح.
- `DAYWELL_KEY_ALIAS`: اسم المفتاح، والافتراضي `daywell`.

وبعدين شغّل:

```sh
./gradlew --no-daemon :app:assembleRelease
```

الناتج: `app/build/outputs/apk/release/app-release.apk`. البناء الموقّع محتاج بيانات توقيع صحيحة؛ لو ناقصة هيفشل بدل إنتاج نسخة جاهزة للتثبيت بتوقيع مختلف.

## حل مشاكل شائعة

- **Python not found:** ثبّت Python 3.11 واضبط `PATH` أو `DAYWELL_BUILD_PYTHON`.
- **SDK location not found:** عرّف `ANDROID_HOME` أو `sdk.dir`.
- **Missing signing secrets:** راجع أسماء أسرار بيئة `release`، أو استخدم **Build APK** للتجربة.
- **App not installed / signature mismatch:** اتأكد إنك بتستخدم نفس مفتاح النسخة المثبتة. نسخة Debug منفصلة عن النسخة الأساسية.
- **Actions فشل قبل بدء الخطوات:** راجع رسالة GitHub وإعدادات Actions وحدود حسابك؛ ملفات المستودع لوحدها ما بتفعّلش صلاحيات حسابك أو رصيده.

مراجع: [Chaquopy](https://chaquo.com/chaquopy/doc/current/android.html)، [تشغيل workflow يدويًا](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)، [تنزيل ملفات البناء](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts).
