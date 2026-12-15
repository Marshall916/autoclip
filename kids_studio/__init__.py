"""Kids Studio: يحوّل فكرة إلى حلقة أطفال من 5 دقائق ويتحقق من جودتها.

المواصفات في docs/research/KIDS_TOOL_DESIGN.md، والدراسة في docs/research/KIDS_VIDEO_STUDY.md.

الوحدات:
- bible      كتاب الشخصيات والعالم والمحظورات
- template   قالب الحلقة (5 دقائق) وجداول الإيقاع حسب العمر
- episode    تحميل الحلقة وأدوات النص العربي
- script_qa  فحص السيناريو قبل الإخراج
- writer     كاتب الحلقة (موجّه LLM + حلقة إصلاح)
- director   تحويل الحلقة إلى صيغة محرك cartoon-studio
- media_qa   فحص الفيديو النهائي (المدة، القطع، الوميض، العلو) وإصلاح العلو
- render     تشغيل محرك cartoon-studio
"""

__version__ = "0.1.0"
