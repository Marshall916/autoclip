# إعدادات Claude Code لهذا المستودع

`settings.json` يحمل متغيرات بيئة فقط، كلها لتقليل استهلاك التوكينز، ولا تغيّر ما يُقال لـClaude ولا طريقة عمله:

| المتغير | الأثر | المصدر |
|---|---|---|
| `CLAUDE_CODE_ENABLE_PROMPT_SUGGESTION=false` | يوقف اقتراح السؤال التالي (طلب خلفي يعيد إرسال المحادثة) | AITMPL `settings/environment/claude-lean-slim.json` (MIT) |
| `CLAUDE_CODE_ENABLE_AWAY_SUMMARY=0` | يوقف ملخص «ماذا حدث في غيابك» | المصدر نفسه |
| `CLAUDE_CODE_DISABLE_TERMINAL_TITLE=1` | يوقف توليد عنوان الجلسة بنموذج | المصدر نفسه |
| `CLAUDE_CODE_DISABLE_AGENT_PROGRESS_SUMMARIES=1` | يوقف ملخصات تقدّم الوكلاء الفرعيين | المصدر نفسه |
| `CLAUDE_CODE_GOAL_CHECKIN_MINUTES=0` | يوقف تذكيرات الهدف الدورية | المصدر نفسه |
| `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS=100000` | يضغط الجلسة الخاملة عند 100 ألف توكن بدل 200 ألف، قبل انتهاء ذاكرة التخزين المؤقت (ساعة) | AITMPL `settings/environment/idle-compaction-early.json` (MIT) |

تحقّقنا (2026-12-18) من أن الأسماء الستة موجودة في نسخة Claude Code 2.1.352 المثبتة في بيئة العمل.
لإلغاء أي أثر: احذف سطره. التفاصيل والحكم على بقية مكوّنات AITMPL في `kids_studio/TOOL_RADAR.md`.
