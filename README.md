# Mofid Autotrader

<div align="center">
  <a href="#">
    <img src="python.png" alt="Python" width="130">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="#">
    <img src="icon/qt.png" alt="Qt" width="120">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="#">
    <img src="icon/selenium.png" alt="Selenium" width="120" height="120">
  </a>
</div>  
  <br>
  <br>
</h1>

<h4 align="center">A minimal desktop app for auto trade on brokerage <a href="https://account.emofid.com/Login" target="_blank">mofid</a>.</h4>

<p align="center">
  <a >
    <img src="https://img.shields.io/badge/selenium-4.11%2B-1D5B79?style=flat&logo=adsf&logoColor=1D5B79&labelColor=blue&color=EF6262">
  </a>
  <a ><img src="https://img.shields.io/badge/Python-3.10%2B-1D5?style=flat&logo=sa&logoColor=1D5B79&labelColor=176B87&color=637E76"></a>
  <a >
      <img src="https://img.shields.io/badge/Pyqt-5-1D5?style=flat&logo=sa&logoColor=1D5B79&labelColor=219C90&color=EE9322">
  </a>
  <a>
    <img src="https://img.shields.io/badge/pyinstaller-6.4-1D5?style=flat&logo=sa&logoColor=1D5B79&labelColor=3A8891&color=F2DEBA">
  </a>
</p>

</a>
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <a>





    
# توضیحات :
- این اپ فاقد هرگونه دیتابیس می باشد، بنابراین هیچ گونه اطلاعات کاربری از شما ذخیره نمی‌شود.
- نام سهم، تعداد، قیمت (ریال) و زمان شروع را در خود برنامه وارد کنید. زمان شروع به وقت تهران است.
- اگر رمز کاربری یا نام کاربری خود را برای دفعه اول اشتباه وارد کرده باشید ، برای ورود در دفعات بعدی باید کد کپچا خواسته شده توسط سایت را به صورت دستی وارد کنید.
- گرفتن بهترین نتیجه برای سرخطی به عوامل متعددی از جمله سرعت اینترنت، پینگ اینترنت و ... بستگی دارد.
- برای تعیین زمان شروع سرخطی معمولا 5 ثانیه قبل از شروع تایم بازار زمان مناسبی است.(بازم بستگی به نت شما دارد)
- این اپ صرفا برای کارگزاری مفید کار می کند.
- از زمان شروع، به محض رسیدن پاسخ هر سفارش، سفارش بعدی ارسال می‌شود (با فاصله حداقل ۲۰۰ میلی‌ثانیه) تا سفارش انجام شود، تعداد سفارش‌های پذیرفته‌شده به حداکثر تعیین‌شده برسد، دکمه توقف را بزنید یا کروم را ببندید.
- **هشدار:** هر سفارش پذیرفته‌شده یک خرید جداگانه است و ممکن است پیش از توقف، یک یا چند سفارش بیشتر از حداکثر تعیین‌شده پذیرفته شود.

# نصب و راه‌اندازی :

### پیش‌نیازها
- [Python](https://www.python.org/downloads/) نسخه ۳.۱۰ یا بالاتر
- [Google Chrome](https://www.google.com/chrome/)
- [Git](https://git-scm.com/downloads)

نیازی به دانلود chromedriver نیست؛ در اولین اجرا نسخه مناسب کروم شما به‌صورت خودکار دانلود می‌شود. برای همین، اولین اجرا به اینترنت نیاز دارد و بهتر است پیش از ساعت بازار انجام شود.

### ۱. دریافت پروژه
```bash
git clone https://github.com/mosamadi/mofid-autotrader.git
cd mofid-autotrader
```

### ۲. نصب
مک و لینوکس:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

ویندوز (Command Prompt):
```bat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### ۳. اجرا
```bash
python manage.py
```
در دفعات بعد کافی است وارد پوشه پروژه شوید، محیط مجازی را فعال کنید (خط `activate`) و همین دستور را اجرا کنید.

### رفع اشکال
- **بسته شدن ناگهانی برنامه در مک (segmentation fault):** نسخه PyQt5 نصب‌شده سازگار نیست. دستور `pip install -r requirements.txt` را دوباره اجرا کنید و PyQt5 را جداگانه نصب نکنید.
- **باز نشدن کروم:** کروم را به‌روزرسانی کنید و مطمئن شوید دانلود chromedriver در شبکه شما مسدود نیست.
- **پیام `B Nazanin` در ترمینال:** بی‌خطر است؛ این فونت روی سیستم شما نصب نیست.

# نحوه استفاده :
1. نام کاربری و رمز عبور مفید را وارد کنید.
2. نام سهم، تعداد، قیمت (ریال)، زمان شروع (به وقت تهران) و حداکثر سفارش پذیرفته‌شده را وارد کنید.
3. دکمه **سرخطی** را بزنید. کروم باز و سفارش آماده می‌شود. اگر سایت کپچا یا کد پیامکی خواست، آن را تا ۲ دقیقه در کروم وارد کنید.
4. ارسال در زمان تعیین‌شده شروع می‌شود. برای پایان دادن، دکمه **توقف** را بزنید.

# فیلمی کوتاه از نحوه کار با نرم افزار

https://github.com/sajadghandehari/mofid-autotrader/assets/84021911/5e9d76df-aa63-4f80-bac7-60167479a280



