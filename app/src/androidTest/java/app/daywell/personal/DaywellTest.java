package app.daywell.personal;

import android.view.View;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.ext.junit.rules.ActivityScenarioRule;
import androidx.test.espresso.ViewInteraction;
import org.junit.Rule;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.assertEquals;
import static androidx.test.espresso.Espresso.*;
import static androidx.test.espresso.action.ViewActions.*;
import static androidx.test.espresso.assertion.ViewAssertions.*;
import static androidx.test.espresso.matcher.ViewMatchers.*;

@RunWith(AndroidJUnit4.class)
public class DaywellTest {
 @Rule public ActivityScenarioRule<MainActivity> rule = new ActivityScenarioRule<>(MainActivity.class);
 private void tap(String text) { onView(withText(text)).perform(scrollTo(),click()); }
 private void field(String label,String value) { onView(withContentDescription(label)).perform(scrollTo(),replaceText(value),androidx.test.espresso.action.ViewActions.closeSoftKeyboard()); }
 private void tab(String text) { onView(withText(text)).perform(click()); }
 private void save() { tap("احفظ"); }

 @Test public void nativeArabicDailyLifeFlow() {
  rule.getScenario().onActivity(a -> assertEquals(View.LAYOUT_DIRECTION_RTL,a.findViewById(android.R.id.content).getLayoutDirection()));
  onView(withText("يومك يستاهل ترتيب.")).check(matches(isDisplayed()));
  tap("+  ضيف خطة ليومك");
  save();
  onView(withText("العنوان: اكتب من حرف واحد لحد 160 حرف.")).check(matches(isDisplayed()));
  field("ناوي تعمل إيه؟","مشي نص ساعة");
  field("ملاحظات (اختياري)","وقت لنفسي بعد الشغل");
  tap("عادية");
  onView(withText("عالية")).perform(click());
  save();
  onView(withText("مشي نص ساعة")).perform(scrollTo()).check(matches(isDisplayed()));
  onView(withContentDescription("خلصت: مشي نص ساعة")).perform(scrollTo(),click());
  onView(withText("خلصت ١ من ١ خطط")).perform(scrollTo()).check(matches(isDisplayed()));

  tab("فلوسي");
  tap("+  سجّل دخل أو مصروف");
  field("الوصف","قهوة ومواصلات");
  field("المبلغ (ج.م)","75.50");
  save();
  onView(withText("قهوة ومواصلات")).perform(scrollTo()).check(matches(isDisplayed()));
  tap("قهوة ومواصلات");
  field("المبلغ (ج.م)","80.25");
  save();
  onView(withText("− ٨٠.٢٥ ج.م")).perform(scrollTo()).check(matches(isDisplayed()));
  tap("ظبّط المرتب الشهري");
  field("المبلغ الشهري (ج.م)","12000");
  save();
  onView(withText("١١,٩١٩.٧٥ ج.م")).perform(scrollTo()).check(matches(isDisplayed()));

  tab("أهدافي");
  tap("+  حط هدف جديد");
  field("الهدف","أقرأ كتب أكتر");
  field("الرقم اللي عايز توصله","12");
  field("وصلت لفين لحد دلوقتي؟","2");
  field("الوحدة (كتب، أيام، جنيه...)","كتب");
  save();
  tap("حدّث تقدّمك");
  field("إجمالي اللي وصلت له دلوقتي","3");
  save();
  onView(withText("٣ / ١٢ كتب  ·  ٢٥%")).perform(scrollTo()).check(matches(isDisplayed()));

  tab("إلهام");
  tap("♡  احفظ المقولة دي");
  onView(withText("♥  محفوظة")).perform(scrollTo()).check(matches(isDisplayed()));
  tap("كلمة تانية");
  onView(withText("حاجة تجرّبها النهارده")).perform(scrollTo()).check(matches(isDisplayed()));
  tab("يومي");
  rule.getScenario().recreate();
  onView(withText("مشي نص ساعة")).perform(scrollTo()).check(matches(isDisplayed()));
  tab("فلوسي");
  onView(withText("١١,٩١٩.٧٥ ج.م")).perform(scrollTo()).check(matches(isDisplayed()));
  tab("يومي");
 }
}
