# 🧪 دليل التجربة السريعة - Quick Test Guide

## الوضع الحالي 📊

✅ الـ Backend Server شغال على: `http://127.0.0.1:5000`

## طريقة التجربة (3 طرق)

### 🎯 الطريقة 1: Test Script (الأسهل)

في terminal جديد، اكتب:

```bash
cd c:\Users\dell\Downloads\Active-Learning-and-Human-Activity-Recognition-feature-final-project-v1\tkinter_facereco_app-main
python test_backend.py
```

هيختبر لك كل الـ APIs خطوة بخطوة! ✨

---

### 🌐 الطريقة 2: المتصفح (Browser)

افتح Chrome/Edge واكتب:

1. **الصفحة الرئيسية:**
   ```
   http://127.0.0.1:5000/
   ```

2. **حالة النظام:**
   ```
   http://127.0.0.1:5000/api/status
   ```

3. **قائمة الكاميرات:**
   ```
   http://127.0.0.1:5000/api/cameras/list
   ```

---

### 🔧 الطريقة 3: PowerShell/CMD Commands

```powershell
# Test 1: الصفحة الرئيسية
curl http://127.0.0.1:5000/

# Test 2: حالة النظام
curl http://127.0.0.1:5000/api/status

# Test 3: إضافة كاميرا
curl -X POST http://127.0.0.1:5000/api/cameras/add -H "Content-Type: application/json" -d "{\"camera_id\":\"cam01\",\"name\":\"Test Camera\",\"source\":\"0\",\"fps\":25}"

# Test 4: قائمة الكاميرات
curl http://127.0.0.1:5000/api/cameras/list

# Test 5: تشغيل الكاميرا
curl -X POST http://127.0.0.1:5000/api/cameras/cam01/start

# Test 6: مشاهدة الـ feed (في المتصفح)
# افتح: http://127.0.0.1:5000/api/cameras/cam01/feed

# Test 7: إحصائيات المخالفات
curl http://127.0.0.1:5000/api/violations/stats?hours=1

# Test 8: توليد تقرير AI
curl -X POST http://127.0.0.1:5000/api/reports/generate -H "Content-Type: application/json" -d "{\"hours\":24}"
```

---

## 📹 كيف تشوف الكاميرا بتشتغل؟

1. **أضف كاميرا** (باستخدام أي طريقة من فوق)
2. **شغل الكاميرا** 
3. **افتح في المتصفح:** 
   ```
   http://127.0.0.1:5000/api/cameras/cam01/feed
   ```

**هتشوف:**
- 📹 Live video من الكاميرا
- 🟢 Bounding boxes على الناس
- ⚠️ Violation labels (لو في مخالفات)
- 🔵 Keypoints على الجسم

---

## 🎬 التجربة الكاملة خطوة بخطوة

### 1️⃣ شغل الـ Server (لو مش شغال)
```bash
cd tkinter_facereco_app-main
python test_api.py
```

### 2️⃣ شغل الـ Test Script (terminal جديد)
```bash
cd tkinter_facereco_app-main
python test_backend.py
```

### 3️⃣ اتبع التعليمات اللي هتظهر

### 4️⃣ افتح المتصفح على:
```
http://127.0.0.1:5000/api/cameras/cam01/feed
```

---

## ✅ اللي المفروض تشوفه:

1. ✅ Server شغال بدون errors
2. ✅ Database اتعملت (`safety_monitoring.db`)
3. ✅ الكاميرا بتشتغل
4. ✅ Detection بيشتغل (بيكتشف الناس)
5. ✅ Violations بتتسجل
6. ✅ Reports بتتولد

---

## 🐛 لو حصلت مشكلة:

### المشكلة: الكاميرا مش بتشتغل
**الحل:** جرب source رقم تاني:
- `"source": "0"` → الكاميرا الأولى
- `"source": "1"` → الكاميرا الثانية
- إلخ...

### المشكلة: Detection بطيء
**الحل:** دي حاجة طبيعية! الـ YOLO models كبيرة. لو عايز أسرع:
- استخدم GPU (لو متاح)
- أو استخدم models أصغر (هنحدثها لاحقاً)

### المشكلة: مفيش violations بتظهر
**الحل:** 
- الـ system بيكشف violations حقيقية بس
- جرب تشيل الـ helmet أو الـ vest (لو في Dataset)
- أو استنى شوية لحد ما يكشف حاجة

---

## 📊 فهم النتائج

### مثال: Violation Response
```json
{
  "frame_id": 123,
  "type": "NO_HELMET",
  "severity": "HIGH",
  "description": "Person without helmet detected.",
  "camera_id": "cam01",
  "timestamp": 1704740400.5,
  "confidence": 0.85
}
```

### مثال: AI Report
```
# Factory Safety Report

## Summary
Total violations detected: 15

## Violations by Type
- NO_HELMET: 8
- NO_VEST: 5
- BENDING_TOO_LONG: 2

## Recommendations
1. Address all HIGH severity violations immediately
2. Review PPE distribution policies
...
```

---

## 🎯 الخطوة الجاية

بعد ما تتأكد إن كل حاجة شغالة:

✅ Phase 1 Backend - **تم بنجاح!**

➡️ Phase 2 Frontend - **Flutter Integration**

---

## 💡 نصائح

- خليك متأكد إن الـ webcam مش مستخدمة في برنامج تاني
- الكشف بياخد كام ثانية في الأول
- لو Ollama مش مثبت، هيستخدم fallback reports (وهيشتغل عادي)
- الـ Database بيتعمل تلقائياً أول مرة

---

**جاهز للتجربة؟ يلا! 🚀**
