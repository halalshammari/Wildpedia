# Wildpedia — المرحلة الأولى

هذا القالب يجهّز داتاسيت صور الحيوانات، يقسمها إلى train/val/test، ويدرّب ResNet18 باستخدام Transfer Learning.

## 1) إنشاء البيئة وتثبيت المكتبات (Windows / VS Code)

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2) تحميل الداتاسيت

حمّل Animal Image Dataset (90 Different Animals) من Kaggle، ثم فك الضغط داخل:
`data/raw/`

قد يكون مجلد الصور بعد فك الضغط بهذا الشكل:
`data/raw/animals/animals/<class_name>/*.jpg`

البرنامج يبحث تلقائياً عن المجلد الذي يحتوي مجلدات الفئات الـ50 المطلوبة.

## 3) فحص المجلدات

```powershell
python scripts/inspect_dataset.py --root data/raw
```

## 4) تقسيم الصور

```powershell
python scripts/prepare_data.py --source data/raw --output data/processed
```

التقسيم الافتراضي لكل فئة: 70% تدريب، 15% تحقق، 15% اختبار.
إذا كان عدد الصور 60 في الفئة، فالناتج المتوقع 42 train و9 val و9 test.

## 5) فحص توفر NVIDIA

```powershell
python -c "import torch; print('CUDA available:', torch.cuda.is_available()); print('Device:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

إذا ظهرت CPU، سيعمل التدريب على المعالج، لكنه قد يكون أبطأ. خطة المشروع الأصلية تقترح Google Colab لتدريب النموذج.

## 6) تدريب ResNet18

```powershell
python scripts/train.py --data data/processed --epochs 12 --batch-size 16
```

أول مرة قد ينزّل PyTorch أوزان ResNet18 المدربة مسبقاً (حوالي 45MB).
النموذج يستخدم CUDA تلقائياً إن كانت متاحة، وإلا يستخدم CPU.

## 7) اختبار صورة واحدة

```powershell
python scripts/predict.py "path/to/your/animal.jpg" --threshold 0.60
```

غيّر مسار الصورة إلى صورة عندك. قيمة threshold هنا أولية وليست معايرة نهائياً.

## مخرجات المرحلة

- `models/best_model.pth`
- `models/class_names.json`
- `models/metrics.json`
- `models/training_history.csv`

## ملاحظة مهمة عن حجم الداتاسيت

داتاسيت Kaggle المذكورة تضم 5,400 صورة موزعة على 90 فئة (حوالي 60 صورة لكل فئة). اختيار 50 فئة يعطي تقريباً 3,000 صورة فقط؛ لذلك هذا خيار سريع لبناء نموذج أولي، لكنه لا يضمن تحقيق هدف 80% Top-1 Accuracy في SRS. إذا كانت الدقة شرطاً أساسياً، قيّمي AwA2 (50 فئة و37,322 صورة) كبديل أكبر، مع العلم أن صورها تقارب 13GB وتأتي معها ملفات ترخيص فردية.
